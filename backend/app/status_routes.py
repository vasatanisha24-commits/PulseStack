from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException,Response
from pydantic import BaseModel,Field,field_validator
from sqlalchemy import func,or_
from sqlalchemy.orm import Session
from .auth import get_current_user
from .database import get_db
from .incidents import write_lock
from .models import Endpoint,Incident,MonitoringResult,StatusPage,StatusPageService,User
from .public_status import new_slug,valid_slug,overall_state
from .reliability import as_utc
from .topology import service_state

router=APIRouter(tags=['Status pages'])


class Selection(BaseModel):
    endpoint_id:int=Field(strict=True,ge=1)
    label:str=Field(min_length=1,max_length=80)

    @field_validator('label',mode='before')
    @classmethod
    def trim(cls,value):return value.strip() if isinstance(value,str) else value


class Draft(BaseModel):
    title:str=Field(min_length=1,max_length=80)
    services:list[Selection]=Field(max_length=30)

    @field_validator('title',mode='before')
    @classmethod
    def trim(cls,value):return value.strip() if isinstance(value,str) else value


def settings(db,owner_id):
    page=db.get(StatusPage,owner_id)
    selected={s.endpoint_id:s.label for s in db.query(StatusPageService).filter(StatusPageService.owner_id==owner_id).all()}
    endpoints=db.query(Endpoint).filter(Endpoint.owner_id==owner_id).order_by(Endpoint.name,Endpoint.id).all()
    return {'title':page.title if page else 'Service status',
            'slug':page.slug if page else None,'is_published':page.is_published if page else False,
            'services':[{'endpoint_id':e.id,'name':e.name,'selected':e.id in selected,
                         'label':selected.get(e.id,'')} for e in endpoints]}


@router.get('/status-page/settings')
def get_settings(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return settings(db,user.id)


@router.put('/status-page/settings')
def save_settings(draft:Draft,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    ids=[s.endpoint_id for s in draft.services]
    if len(ids)!=len(set(ids)):raise HTTPException(422,'Duplicate service selection')
    with write_lock:
        owned={e.id for e in db.query(Endpoint.id).filter(Endpoint.owner_id==user.id,Endpoint.id.in_(ids)).all()} if ids else set()
        if owned!=set(ids):raise HTTPException(404,'Service not found')
        page=db.get(StatusPage,user.id)
        if page is None:
            page=StatusPage(owner_id=user.id,slug=new_slug(),title=draft.title,is_published=False)
            db.add(page);db.flush()
        if page.is_published and not ids:raise HTTPException(422,'Unpublish before removing every service')
        page.title=draft.title;page.updated_at=datetime.now(timezone.utc)
        db.query(StatusPageService).filter(StatusPageService.owner_id==user.id).delete(synchronize_session=False)
        db.add_all([StatusPageService(owner_id=user.id,endpoint_id=s.endpoint_id,label=s.label) for s in draft.services])
        db.commit()
    return settings(db,user.id)


def require_page(db,owner_id):
    page=db.get(StatusPage,owner_id)
    if page is None:raise HTTPException(404,'Save a status-page draft first')
    return page


@router.post('/status-page/publish')
def publish(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    with write_lock:
        page=require_page(db,user.id)
        selected=db.query(StatusPageService).join(Endpoint,Endpoint.id==StatusPageService.endpoint_id).filter(
            StatusPageService.owner_id==user.id,Endpoint.owner_id==user.id).count()
        if not selected:raise HTTPException(422,'Choose at least one service')
        page.is_published=True;page.updated_at=datetime.now(timezone.utc);db.commit()
    return settings(db,user.id)


@router.post('/status-page/unpublish')
def unpublish(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    with write_lock:
        page=require_page(db,user.id)
        page.is_published=False;page.updated_at=datetime.now(timezone.utc);db.commit()
    return settings(db,user.id)


@router.post('/status-page/rotate')
def rotate(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    with write_lock:
        page=require_page(db,user.id)
        page.slug=new_slug();page.updated_at=datetime.now(timezone.utc);db.commit()
    return settings(db,user.id)

def public_page(db,slug):
    if not valid_slug(slug):raise HTTPException(404,'Status page not found')
    page=db.query(StatusPage).join(User,User.id==StatusPage.owner_id).filter(StatusPage.slug==slug,StatusPage.is_published.is_(True),User.is_active.is_(True)).first()
    if page is None:raise HTTPException(404,'Status page not found')
    return page


def stamp(value):
    return as_utc(value).isoformat() if value else None


@router.get('/status-page/public/{slug}')
def public_status(slug:str,response:Response,db:Session=Depends(get_db)):
    page=public_page(db,slug)
    response.headers['Cache-Control']='no-store'
    response.headers['X-Robots-Tag']='noindex, nofollow'
    response.headers['Referrer-Policy']='no-referrer'
    ranked=db.query(
        MonitoringResult.endpoint_id.label('endpoint_id'),
        MonitoringResult.is_available.label('available'),
        MonitoringResult.checked_at.label('checked_at'),
        func.row_number().over(partition_by=MonitoringResult.endpoint_id,
            order_by=(MonitoringResult.checked_at.desc(),MonitoringResult.id.desc())).label('position')
    ).join(StatusPageService,StatusPageService.endpoint_id==MonitoringResult.endpoint_id).filter(
        StatusPageService.owner_id==page.owner_id).subquery()
    rows=db.query(StatusPageService.label,Endpoint.is_active,ranked.c.available,ranked.c.checked_at).select_from(StatusPageService).join(
        Endpoint,Endpoint.id==StatusPageService.endpoint_id).outerjoin(
        ranked,(ranked.c.endpoint_id==Endpoint.id)&(ranked.c.position==1)
    ).filter(StatusPageService.owner_id==page.owner_id,Endpoint.owner_id==page.owner_id).order_by(StatusPageService.label).all()
    services=[{'label':label,'status':service_state(active,available),'checked_at':stamp(checked_at)}
              for label,active,available,checked_at in rows]
    return {'title':page.title,'overall_status':overall_state(s['status'] for s in services),'services':services,
            'incidents':recent_public_incidents(db,page.owner_id)}

def recent_public_incidents(db,owner_id):
    from datetime import timedelta
    cutoff=datetime.now(timezone.utc)-timedelta(days=7)
    rows=db.query(StatusPageService.label,Incident.opened_at,Incident.resolved_at).select_from(StatusPageService).join(
        Endpoint,Endpoint.id==StatusPageService.endpoint_id
    ).join(Incident,Incident.endpoint_id==Endpoint.id).filter(
        StatusPageService.owner_id==owner_id,Endpoint.owner_id==owner_id,
        or_(Incident.resolved_at.is_(None),Incident.resolved_at>=cutoff)
    ).order_by(Incident.opened_at.desc(),Incident.id.desc()).limit(20).all()
    return [{'label':label,'opened_at':stamp(opened),'resolved_at':stamp(resolved)}
            for label,opened,resolved in rows]

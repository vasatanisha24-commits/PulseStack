import { Download } from 'lucide-react';
import { createMonitoringCsv } from '../lib/report.js';

export default function ReportExport({ checks }) {
  function downloadReport() {
    const csv = createMonitoringCsv(checks);

    const blob = new Blob(
      ['\uFEFF', csv],
      { type: 'text/csv;charset=utf-8;' }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement('a');

    const date = new Date()
      .toISOString()
      .slice(0, 10);

    link.href = url;
    link.download = `pulsestack-monitoring-${date}.csv`;

    document.body.appendChild(link);

    link.click();
    link.remove();

    window.setTimeout(
      () => URL.revokeObjectURL(url),
      1000
    );
  }

  return (
    <button
      className="button secondary-button"
      disabled={!checks.length}
      onClick={downloadReport}
      title="Export currently loaded monitoring records"
    >
      <Download size={17} />
      Export CSV
    </button>
  );
}

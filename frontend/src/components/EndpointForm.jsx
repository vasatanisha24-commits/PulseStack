import { useState } from 'react';
import { Plus, X } from 'lucide-react';

export default function EndpointForm({
  onCreate,
  onClose,
  disabled
}) {
  const [name, setName] = useState('');
  const [url, setUrl] = useState('');
  const [method, setMethod] = useState('GET');

  async function submit(event) {
    event.preventDefault();

    const success = await onCreate({
      name: name.trim(),
      url: url.trim(),
      method
    });

    if (success) {
      setName('');
      setUrl('');
      setMethod('GET');
      onClose();
    }
  }

  return (
    <section className="panel endpoint-form" id="add-endpoint">
      <div className="panel-heading">
        <div>
          <h2>Register new endpoint</h2>
          <p>Connect a service to your monitoring workspace.</p>
        </div>

        <button
          className="icon-button"
          onClick={onClose}
          aria-label="Close endpoint form"
          disabled={disabled}
        >
          <X size={20} />
        </button>
      </div>

      <form onSubmit={submit}>
        <div className="form-grid">
          <label>
            Service name
            <input
              autoFocus
              required
              maxLength={100}
              value={name}
              onChange={event => setName(event.target.value)}
              placeholder="GitHub API"
            />
          </label>

          <label>
            Endpoint URL
            <input
              required
              type="url"
              value={url}
              onChange={event => setUrl(event.target.value)}
              placeholder="https://api.github.com"
            />
          </label>

          <label>
            HTTP method
            <select
              value={method}
              onChange={event => setMethod(event.target.value)}
            >
              <option>GET</option>
              <option>HEAD</option>
            </select>
          </label>
        </div>

        <p className="form-hint">
          Approved development hosts: example.com, httpbin.org,
          jsonplaceholder.typicode.com and api.github.com.
        </p>

        <button
          className="button primary-button"
          disabled={disabled || !name.trim() || !url.trim()}
        >
          <Plus size={17} />
          Register endpoint
        </button>
      </form>
    </section>
  );
}

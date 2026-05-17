import { useEffect, useState } from 'react';

const emptyForm = { title: '' };

function App() {
  const [tasks, setTasks] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  async function loadTasks() {
    try {
      setLoading(true);
      setError('');
      const response = await fetch('/api/tasks');
      if (!response.ok) {
        throw new Error('Could not load tasks.');
      }
      const data = await response.json();
      setTasks(data);
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTasks();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!form.title.trim()) {
      setError('Enter a task before submitting.');
      return;
    }

    try {
      setSubmitting(true);
      setError('');
      const response = await fetch('/api/tasks', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ title: form.title.trim() }),
      });

      if (!response.ok) {
        throw new Error('Could not create task.');
      }

      setForm(emptyForm);
      await loadTasks();
    } catch (submitError) {
      setError(submitError.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(taskId) {
    try {
      setError('');
      const response = await fetch(`/api/tasks/${taskId}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error('Could not delete task.');
      }

      setTasks((currentTasks) => currentTasks.filter((task) => task.id !== taskId));
    } catch (deleteError) {
      setError(deleteError.message);
    }
  }

  return (
    <main className="page-shell">
      <section className="card">
        <div className="card-header">
          <div>
            <p className="eyebrow">Kubernetes Demo App</p>
            <h1>Task Notes App</h1>
            <p className="subtle-text">
              A deliberately simple UI so the real focus can stay on Docker, Services,
              Deployments, and Kubernetes workflows.
            </p>
          </div>
        </div>

        <form className="task-form" onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Write a short task or note"
            value={form.title}
            onChange={(event) => setForm({ title: event.target.value })}
            maxLength={200}
          />
          <button type="submit" disabled={submitting}>
            {submitting ? 'Saving...' : 'Add task'}
          </button>
        </form>

        {error && <p className="message error">{error}</p>}

        <div className="task-list-wrapper">
          <div className="list-header">
            <h2>Tasks</h2>
            <button type="button" className="secondary-button" onClick={loadTasks}>
              Refresh
            </button>
          </div>

          {loading ? (
            <p className="message">Loading tasks...</p>
          ) : tasks.length === 0 ? (
            <p className="message">No tasks yet. Add one to test the full stack flow.</p>
          ) : (
            <ul className="task-list">
              {tasks.map((task) => (
                <li key={task.id}>
                  <div>
                    <p className="task-title">{task.title}</p>
                    <p className="task-meta">
                      Created: {new Date(task.created_at).toLocaleString()}
                    </p>
                  </div>
                  <button type="button" className="delete-button" onClick={() => handleDelete(task.id)}>
                    Delete
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>
    </main>
  );
}

export default App;

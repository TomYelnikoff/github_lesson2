import { useEffect, useState } from 'react';

async function request(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || 'The request failed. Please try again.');
  }
  return response.json();
}

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState('');
  const [loading, setLoading] = useState(true);
  const [loadFailed, setLoadFailed] = useState(false);
  const [saving, setSaving] = useState(false);
  const [updating, setUpdating] = useState([]);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    const controller = new AbortController();
    request('/api/tasks', { signal: controller.signal })
      .then(setTasks)
      .catch((err) => {
        if (err.name !== 'AbortError') {
          setLoadFailed(true);
          setError('Could not load tasks. Make sure the Python server is running, then refresh.');
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);

  async function addTask(event) {
    event.preventDefault();
    const cleanTitle = title.trim();
    if (!cleanTitle || saving) return;
    setSaving(true);
    setError('');
    try {
      const task = await request('/api/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: cleanTitle }),
      });
      setTasks((current) => [...current, task]);
      setTitle('');
      setFilter('all');
    } catch (err) {
      setError(err.message === 'Failed to fetch'
        ? 'Could not add the task. Check that the server is running and try again.'
        : err.message);
    } finally {
      setSaving(false);
    }
  }

  async function toggleTask(task) {
    setUpdating((current) => [...current, task.id]);
    setError('');
    try {
      const updated = await request(`/api/tasks/${task.id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ done: !task.done }),
      });
      setTasks((current) => current.map((item) => item.id === updated.id ? updated : item));
    } catch (err) {
      setError(err.message === 'Failed to fetch'
        ? 'Could not update the task. Check that the server is running and try again.'
        : err.message);
    } finally {
      setUpdating((current) => current.filter((id) => id !== task.id));
    }
  }

  const doneCount = tasks.filter((task) => task.done).length;
  const remainingCount = tasks.length - doneCount;
  const visibleTasks = tasks.filter((task) => (
    filter === 'all' || (filter === 'done' ? task.done : !task.done)
  ));

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="m5 12 4.5 4.5L19 7" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
          <span>Task list</span>
        </div>
        <span className="topbar-note">A little space to get things done</span>
      </header>

      <main className="main">
        <div className="heading">
          <h1>Make room for what matters.</h1>
          <p>A simple list for everything on your mind.</p>
        </div>

        <section className="task-panel" aria-labelledby="list-heading">
          <div className="panel-heading">
            <div>
              <h2 id="list-heading">Alex's tasks</h2>
              <p aria-live="polite">
                {loading ? 'Loading your list...' : loadFailed ? 'Your list is unavailable.' : `${remainingCount} ${remainingCount === 1 ? 'task' : 'tasks'} left to do`}
              </p>
            </div>
            {!loading && !loadFailed && tasks.length > 0 && (
              <div className="progress-summary">
                <span>{doneCount} of {tasks.length} completed</span>
                <progress value={doneCount} max={tasks.length} aria-label="Tasks completed" />
              </div>
            )}
          </div>

          <form className="add-form" onSubmit={addTask}>
            <label className="sr-only" htmlFor="task-title">New task</label>
            <input
              id="task-title"
              type="text"
              placeholder="What needs to get done?"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              maxLength={200}
              disabled={loading || loadFailed}
              readOnly={saving}
            />
            <button type="submit" disabled={loading || loadFailed || saving || !title.trim()}>
              <svg aria-hidden="true" viewBox="0 0 20 20" fill="none">
                <path d="M10 4v12M4 10h12" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
              </svg>
              {saving ? 'Adding...' : 'Add task'}
            </button>
          </form>

          {error && <p className="error" role="alert">{error}</p>}

          {!loading && tasks.length > 0 && (
            <div className="list-toolbar">
              <div className="filters" role="group" aria-label="Filter tasks">
                {[
                  ['all', 'All'],
                  ['open', 'To do'],
                  ['done', 'Done'],
                ].map(([value, label]) => (
                  <button
                    key={value}
                    type="button"
                    className={filter === value ? 'filter active' : 'filter'}
                    aria-pressed={filter === value}
                    onClick={() => setFilter(value)}
                  >
                    {label}
                  </button>
                ))}
              </div>
              <span className="list-count">{visibleTasks.length} {visibleTasks.length === 1 ? 'task' : 'tasks'}</span>
            </div>
          )}

          {!loading && tasks.length === 0 && !error && (
            <div className="empty">
              <div className="empty-check" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="m5 12 4.5 4.5L19 7" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>
              <h3>A fresh start</h3>
              <p>Add your first task above. One thing at a time.</p>
            </div>
          )}

          {tasks.length > 0 && visibleTasks.length === 0 && (
            <div className="empty filtered-empty">
              <h3>{filter === 'done' ? 'No completed tasks yet' : 'Nothing left to do'}</h3>
              <p>{filter === 'done' ? 'Completed tasks will appear here.' : 'Your open tasks will appear here.'}</p>
            </div>
          )}

          {visibleTasks.length > 0 && (
            <ul className="task-list">
              {visibleTasks.map((task) => (
                <li key={task.id} className={task.done ? 'task done' : 'task'}>
                  <label>
                    <input
                      type="checkbox"
                      checked={task.done}
                      disabled={updating.includes(task.id)}
                      onChange={() => toggleTask(task)}
                    />
                    <span className="task-title">{task.title}</span>
                  </label>
                </li>
              ))}
            </ul>
          )}
        </section>
        <p className="footer-note">Your list is saved on this computer.</p>
      </main>
    </div>
  );
}

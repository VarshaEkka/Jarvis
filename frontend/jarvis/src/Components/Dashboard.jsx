
function Dashboard() {
  return (
    <section className="dashboard-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">OVERVIEW</span>
          <h2>System Dashboard</h2>
        </div>
        <span className="live-tag">LIVE</span>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <span className="stat-icon">◉</span>
          <p>Core Status</p>
          <h3>ONLINE</h3>
          <small>System operational</small>
        </div>

        <div className="stat-card">
          <span className="stat-icon">⌁</span>
          <p>Voice Module</p>
          <h3>READY</h3>
          <small>Awaiting input</small>
        </div>

        <div className="stat-card">
          <span className="stat-icon">✧</span>
          <p>AI Engine</p>
          <h3>ONLINE</h3>
          <small>Backend connected</small>
        </div>

        <div className="stat-card">
          <span className="stat-icon">⌘</span>
          <p>Interface</p>
          <h3>CONNECTED</h3>
          <small>Frontend active</small>
        </div>
      </div>

      <div className="activity-panel">
        <div className="panel-heading">
          <h3>System Activity</h3>
          <span>SESSION LOG</span>
        </div>

        <div className="activity-row">
          <span className="activity-dot"></span>
          <p>Interface initialized successfully</p>
          <small>READY</small>
        </div>

        <div className="activity-row">
          <span className="activity-dot"></span>
          <p>Dashboard modules loaded</p>
          <small>READY</small>
        </div>

        <div className="activity-row">
          <span className="activity-dot"></span>
          <p>Awaiting user command</p>
          <small>ACTIVE</small>
        </div>
      </div>
    </section>
  );
}

export default Dashboard;

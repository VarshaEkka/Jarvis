
function Header() {
  return (
    <header className="topbar">
      <div className="brand">
        <div className="brand-logo">J</div>
        <div>
          <h2>J.A.R.V.I.S.</h2>
          <span>CORE INTELLIGENCE SYSTEM</span>
        </div>
      </div>

      <div className="header-right">
        <div className="online-status">
          <span className="pulse-dot"></span>
          ALL SYSTEMS ONLINE
        </div>
        <div className="system-version">V 1.0.0</div>
      </div>
    </header>
  );
}

export default Header;


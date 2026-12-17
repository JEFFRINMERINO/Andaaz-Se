
import { NavLink, Routes, Route } from "react-router-dom";
import {
  House,
  BookOpen,
  Mic,
  Heart,
  Menu,
  Leaf,
} from "lucide-react";

import Dashboard from "./pages/Dashboard";
import "./App.css";

function App() {
  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Leaf /></div>
          <div>
            <h2>Andaaz Se</h2>
            <span>Recipes with memories</span>
          </div>
        </div>

        <p className="nav-label">MENU</p>

        <nav>
          <NavLink to="/" end>
            <House size={19} /> Dashboard
          </NavLink>
          <NavLink to="/record">
            <Mic size={19} /> Record recipe
          </NavLink>
          <NavLink to="/library">
            <BookOpen size={19} /> Recipe library
          </NavLink>
        </nav>

        <div className="sidebar-bottom">
          <Heart size={18} />
          <p>Keeping family traditions alive, one recipe at a time.</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <button className="mobile-menu" aria-label="Menu">
            <Menu />
          </button>
          <span>My kitchen archive</span>
          <div className="profile-circle">S</div>
        </header>

        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="*" element={<Dashboard />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;

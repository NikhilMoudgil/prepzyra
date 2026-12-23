import React, { useState } from "react";
import { NavLink, Link, useNavigate } from "react-router-dom";
import "./SideBar.css";
import { getUser, clearSession } from "../lib/auth";


import {
  GraduationCap,
  LayoutDashboard,
  BookOpen,
  Upload,
  Brain,
  BarChart3,
  CalendarDays,
  Menu,
  X,
  LogOut
} from "lucide-react";

function SideBar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const navigate = useNavigate();

  const user = getUser();
  const userName = user?.name || "Student";
  const userInitial = userName.charAt(0).toUpperCase();

  const closeMenu = () => setMenuOpen(false);

  const handleSignOut = () => {
    clearSession();
    closeMenu();
    navigate("/login", { replace: true });
  };

  return (
    <>
      {/* Mobile hamburger button */}
      <button
        className="mobile-menu-btn"
        onClick={() => setMenuOpen(!menuOpen)}
        aria-label="Toggle sidebar"
      >
        {menuOpen ? <X size={24} /> : <Menu size={24} />}
      </button>

      {/* Background overlay */}
      {menuOpen && (
        <div
          className="sidebar-overlay"
          onClick={closeMenu}
        ></div>
      )}

      {/* Sidebar */}
      <aside className={`sidebar ${menuOpen ? "mobile-open" : ""}`}>

        <div className="dashboard-logo">
          <GraduationCap size={28} />
          <span>Prepzyra</span>
        </div>

        <p className="sidebar-label">MENU</p>

        <nav className="sidebar-nav">
          <NavLink to="/dashboard" onClick={closeMenu}>
            <LayoutDashboard size={19} /> Dashboard
          </NavLink>

          <NavLink to="/subjects" onClick={closeMenu}>
            <BookOpen size={19} /> My Subjects
          </NavLink>

          <NavLink to="/upload" onClick={closeMenu}>
            <Upload size={19} /> Study Materials
          </NavLink>

          <NavLink to="/ai-assistant" onClick={closeMenu}>
            <Brain size={19} /> AI Assistant
          </NavLink>

          <NavLink to="/pyq-analysis" onClick={closeMenu}>
            <BarChart3 size={19} /> PYQ Analysis
          </NavLink>

          <NavLink to="/study-plan" onClick={closeMenu}>
            <CalendarDays size={19} /> Study Plan
          </NavLink>
        </nav>
        <div>
          <NavLink
            to="/settings"
            className="sidebar-profile-link"
            onClick={closeMenu}
          >
            <div className="sidebar-profile">
              <div className="profile-avatar">
                {userInitial}
              </div>

              <div className="profile-info">
                <strong>{userName}</strong>
                <small>{"Free Account"}</small>
              </div>
            </div>
          </NavLink>



          {/* Sign Out Button */}
          <button
            className="sidebar-signout"
            onClick={handleSignOut}
          >
            <LogOut size={19} />
            <span>Sign Out</span>
          </button>

        </div>
      </aside>
    </>
  );
}

export default SideBar;

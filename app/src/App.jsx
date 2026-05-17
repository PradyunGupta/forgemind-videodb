import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import { useState } from 'react';
import { Home } from './pages/Home';
import { Timeline } from './pages/Timeline';
import { Search } from './pages/Search';
import { useCapture } from './hooks/useCapture';

function App() {
  // Shared recording state for the nav indicator
  const { isRecording } = useCapture('default-user');

  return (
    <BrowserRouter>
      <div className="app">
        <nav className="nav">
          <div className="nav__brand">
            <span className="nav__logo">⚡</span>
            <span className="nav__name">ForgeMind</span>
          </div>
          <div className="nav__links">
            <NavLink to="/" end>Home</NavLink>
            <NavLink to="/timeline">Timeline</NavLink>
            <NavLink to="/search">Search</NavLink>
          </div>
          {isRecording && (
            <div className="nav__recording">
              <span className="recording-dot" />
              Recording
            </div>
          )}
        </nav>
        <main className="main">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/timeline" element={<Timeline />} />
            <Route path="/search" element={<Search />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;

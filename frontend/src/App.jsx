import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import ChatInterface from './components/ChatInterface';
import StudyPlanDashboard from './pages/StudyPlanDashboard';
import ProgressView from './pages/ProgressView';
import Onboarding from './pages/Onboarding';
import { useChat } from './hooks/useChat';
import './App.css';

const Nav = () => {
  const location = useLocation();
  const learnerId = localStorage.getItem('learner_id');

  if (!learnerId && location.pathname !== '/onboarding') {
    return null;
  }

  return (
    <nav className="side-nav">
      <div className="nav-logo">🎓</div>
      <Link to="/" className={`nav-item ${location.pathname === '/' ? 'active' : ''}`} title="Chat">
        <span className="nav-icon">💬</span>
        <span className="nav-text">Chat</span>
      </Link>
      <Link to="/dashboard" className={`nav-item ${location.pathname === '/dashboard' ? 'active' : ''}`} title="Dashboard">
        <span className="nav-icon">📊</span>
        <span className="nav-text">Dashboard</span>
      </Link>
      <Link to="/progress" className={`nav-item ${location.pathname === '/progress' ? 'active' : ''}`} title="Progress">
        <span className="nav-icon">📈</span>
        <span className="nav-text">Progress</span>
      </Link>
    </nav>
  );
};

function App() {
  const [learner, setLearner] = useState(null);
  const { messages, sendMessage, isLoading, clearChat } = useChat();
  const [studyPlan, setStudyPlan] = useState(null);

  React.useEffect(() => {
    const checkLearner = () => {
      const learnerId = localStorage.getItem('learner_id');
      if (learnerId) {
        setLearner({ id: learnerId });
      } else {
        setLearner(null);
      }
    };
    checkLearner();
    window.addEventListener('storage', checkLearner);
    return () => window.removeEventListener('storage', checkLearner);
  }, []);

  const handleProfileCreated = (profile) => {
    setLearner(profile);
  };

  return (
    <Router>
      <div className="app-layout">
        <Nav />
        <main className="main-content">
          <Routes>
            <Route
              path="/"
              element={
                learner ? (
                  <ChatInterface
                    messages={messages}
                    onSendMessage={(msg) => sendMessage(msg, learner.id)}
                    isLoading={isLoading}
                    onRefresh={clearChat}
                  />
                ) : (
                  <Onboarding onProfileCreated={handleProfileCreated} />
                )
              }
            />
            <Route path="/onboarding" element={<Onboarding onProfileCreated={handleProfileCreated} />} />
            <Route path="/dashboard" element={<StudyPlanDashboard studyPlan={studyPlan} />} />
            <Route path="/progress" element={<ProgressView />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;

import React from 'react';
import { Link } from 'react-router-dom';
import './Dashboard.css';

const StudyPlanDashboard = ({ studyPlan }) => {
    if (!studyPlan) {
        return (
            <div className="dashboard-empty">
                <div className="empty-content">
                    <div className="empty-icon">📅</div>
                    <h1>No Active Study Plan</h1>
                    <p>Talk to our AI Assistant to create your personalized learning roadmap.</p>
                    <Link to="/" className="btn-primary">Start Planning</Link>
                </div>
            </div>
        );
    }

    const { subject, goal, plan_data } = studyPlan;

    return (
        <div className="dashboard-container">
            <header className="dashboard-header">
                <div>
                    <h1>Your Study Plan</h1>
                    <p className="subtitle">{subject} - {goal}</p>
                </div>
                <div className="progress-badge">75% Complete</div>
            </header>

            <div className="dashboard-grid">
                <section className="current-focus">
                    <h2>🎯 Current Focus</h2>
                    <div className="focus-card">
                        <h3>{plan_data.daily_schedule[0].topic}</h3>
                        <ul>
                            {plan_data.daily_schedule[0].subtopics.map((s, i) => (
                                <li key={i}>{s}</li>
                            ))}
                        </ul>
                        <div className="focus-footer">
                            <span className="time-tag">⏱️ {plan_data.daily_schedule[0].time_allocation} mins</span>
                            <button className="btn-small">Mark as Done</button>
                        </div>
                    </div>
                </section>

                <section className="weekly-overview">
                    <h2>📅 Weekly Milestones</h2>
                    <div className="timeline">
                        {plan_data.weekly_goals.map((week, i) => (
                            <div key={i} className={`timeline-item ${i === 0 ? 'active' : ''}`}>
                                <div className="timeline-marker"></div>
                                <div className="timeline-content">
                                    <h4>Week {week.week}</h4>
                                    <p>{week.goal}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </section>

                <section className="recommended-resources">
                    <h2>📚 Today's Resources</h2>
                    <div className="resource-list">
                        <div className="resource-card">
                            <span className="res-icon">📺</span>
                            <div className="res-info">
                                <h4>Introduction Video</h4>
                                <p>15 mins • YouTube</p>
                            </div>
                        </div>
                        <div className="resource-card">
                            <span className="res-icon">📝</span>
                            <div className="res-info">
                                <h4>Key Concepts PDF</h4>
                                <p>Reading • Resource Hub</p>
                            </div>
                        </div>
                    </div>
                </section>
            </div>
        </div>
    );
};

export default StudyPlanDashboard;

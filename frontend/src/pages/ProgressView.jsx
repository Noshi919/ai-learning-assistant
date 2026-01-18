import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, Cell } from 'recharts';
import './ProgressView.css';

const mockData = [
    { name: 'Mon', hours: 2, accuracy: 85 },
    { name: 'Tue', hours: 1.5, accuracy: 78 },
    { name: 'Wed', hours: 3, accuracy: 92 },
    { name: 'Thu', hours: 2.5, accuracy: 88 },
    { name: 'Fri', hours: 4, accuracy: 95 },
    { name: 'Sat', hours: 1, accuracy: 82 },
    { name: 'Sun', hours: 2, accuracy: 90 },
];

const topicData = [
    { name: 'Concepts', value: 92, color: '#667eea' },
    { name: 'Problems', value: 78, color: '#764ba2' },
    { name: 'Theory', value: 85, color: '#4fd1c5' },
];

const ProgressView = () => {
    return (
        <div className="progress-container">
            <header className="progress-header">
                <h1>Learning Analytics</h1>
                <p>Your performance trends and insights</p>
            </header>

            <div className="stats-row">
                <div className="stat-box">
                    <span className="stat-label">Total Time</span>
                    <span className="stat-number">16h 30m</span>
                    <span className="stat-trend up">+2.5h this week</span>
                </div>
                <div className="stat-box">
                    <span className="stat-label">Avg. Accuracy</span>
                    <span className="stat-number">88.5%</span>
                    <span className="stat-trend up">+4% this week</span>
                </div>
                <div className="stat-box">
                    <span className="stat-label">Streak</span>
                    <span className="stat-number">5 Days</span>
                    <span className="stat-trend">Personal best: 12</span>
                </div>
            </div>

            <div className="charts-grid">
                <div className="chart-card large">
                    <h3>📈 Study Time & Accuracy</h3>
                    <div className="chart-wrapper">
                        <ResponsiveContainer width="100%" height={300}>
                            <LineChart data={mockData}>
                                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                                <XAxis dataKey="name" axisLine={false} tickLine={false} />
                                <YAxis axisLine={false} tickLine={false} />
                                <Tooltip
                                    contentStyle={{ borderRadius: '10px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                                />
                                <Line
                                    type="monotone"
                                    dataKey="accuracy"
                                    stroke="#667eea"
                                    strokeWidth={3}
                                    dot={{ r: 4, fill: '#667eea' }}
                                    activeDot={{ r: 6 }}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                <div className="chart-card">
                    <h3>📊 Topic Mastery</h3>
                    <div className="chart-wrapper">
                        <ResponsiveContainer width="100%" height={250}>
                            <BarChart data={topicData} layout="vertical">
                                <XAxis type="number" hide />
                                <YAxis dataKey="name" type="category" axisLine={false} tickLine={false} />
                                <Tooltip cursor={{ fill: 'transparent' }} />
                                <Bar dataKey="value" radius={[0, 10, 10, 0]} barSize={20}>
                                    {topicData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={entry.color} />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                <div className="insights-card">
                    <h3>💡 Learning Insights</h3>
                    <div className="insight-item">
                        <span className="insight-icon">🔥</span>
                        <div className="insight-text">
                            <p>You're most productive on <strong>Fridays</strong> between 2 PM and 4 PM.</p>
                        </div>
                    </div>
                    <div className="insight-item">
                        <span className="insight-icon">🎯</span>
                        <div className="insight-text">
                            <p>Your accuracy in <strong>Problem Solving</strong> has improved by 15%.</p>
                        </div>
                    </div>
                    <div className="insight-item warning">
                        <span className="insight-icon">⚠️</span>
                        <div className="insight-text">
                            <p>Consider reviewing <strong>Theory Basics</strong> to boost your overall score.</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ProgressView;

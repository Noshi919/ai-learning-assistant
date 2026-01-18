import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { profileService } from '../services/api';
import './Onboarding.css';

const Onboarding = ({ onProfileCreated }) => {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        name: '',
        email: '',
        learning_style: 'visual',
        daily_time_available: 30,
        goals: '',
        subjects: ''
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: value
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError(null);

        try {
            // Format data for API
            const profileData = {
                name: formData.name,
                email: formData.email,
                learning_style: formData.learning_style,
                daily_time_available: parseInt(formData.daily_time_available),
                goals: { primary: formData.goals },
                subjects: formData.subjects.split(',').map(s => s.trim()).filter(s => s)
            };

            const result = await profileService.createProfile(profileData);

            if (result) {
                localStorage.setItem('learner_id', result.id);
                if (onProfileCreated) onProfileCreated(result);
                navigate('/');
                window.location.reload();
            }
        } catch (err) {
            console.error('Failed to create profile:', err);
            setError('Failed to create profile. Please check your connection and try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="onboarding-container">
            <h1>Welcome! 👋</h1>
            <p style={{ textAlign: 'center', marginBottom: '30px', color: '#666' }}>
                Let's set up your personalized learning profile.
            </p>

            {error && <div style={{ color: '#ef4444', backgroundColor: '#fee2e2', padding: '12px', borderRadius: '8px', marginBottom: '20px' }}>{error}</div>}

            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label htmlFor="name">Full Name</label>
                    <input
                        type="text"
                        id="name"
                        name="name"
                        value={formData.name}
                        onChange={handleChange}
                        placeholder="John Doe"
                        required
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="email">Email Address</label>
                    <input
                        type="email"
                        id="email"
                        name="email"
                        value={formData.email}
                        onChange={handleChange}
                        placeholder="john@example.com"
                        required
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="learning_style">Preferred Learning Style</label>
                    <select
                        id="learning_style"
                        name="learning_style"
                        value={formData.learning_style}
                        onChange={handleChange}
                    >
                        <option value="visual">Visual (Diagrams, Videos)</option>
                        <option value="auditory">Auditory (Lectures, Podcasts)</option>
                        <option value="reading">Reading/Writing (Notes, Books)</option>
                        <option value="kinesthetic">Kinesthetic (Hands-on, Practice)</option>
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="daily_time_available">Daily Time Available (minutes)</label>
                    <input
                        type="number"
                        id="daily_time_available"
                        name="daily_time_available"
                        value={formData.daily_time_available}
                        onChange={handleChange}
                        min="10"
                        max="480"
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="subjects">Subjects of Interest (comma separated)</label>
                    <input
                        type="text"
                        id="subjects"
                        name="subjects"
                        value={formData.subjects}
                        onChange={handleChange}
                        placeholder="Python, React, Machine Learning"
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="goals">What is your main learning goal?</label>
                    <textarea
                        id="goals"
                        name="goals"
                        value={formData.goals}
                        onChange={handleChange}
                        placeholder="I want to become a full-stack developer in 6 months..."
                        rows="3"
                    />
                </div>

                <button type="submit" className="submit-btn" disabled={loading}>
                    {loading ? 'Creating Profile...' : 'Get Started'}
                </button>
            </form>
        </div>
    );
};

export default Onboarding;

import { useState, useEffect } from 'react';
import { chatService } from '../services/api';

export const useChat = () => {
    const [messages, setMessages] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [sessionId, setSessionId] = useState(null);
    const [learnerId, setLearnerId] = useState(null);

    useEffect(() => {
        // Initialize session
        const initSession = async () => {
            try {
                // Check if we have a session in localStorage
                let storedSessionId = localStorage.getItem('sessionId');
                let storedLearnerId = localStorage.getItem('learner_id');

                if (!storedSessionId) {
                    storedSessionId = await chatService.createSession();
                    localStorage.setItem('sessionId', storedSessionId);
                }

                setSessionId(storedSessionId);
                setLearnerId(storedLearnerId);

                // Load initial greeting
                setMessages([{
                    role: 'assistant',
                    content: `👋 Hello! I'm your AI Learning Assistant. I'm here to help you achieve your learning goals!

I can help you with:
📚 Creating personalized study plans
📖 Finding learning resources
❓ Solving doubts and answering questions
📊 Tracking your progress
✅ Taking quizzes and assessments
💪 Staying motivated

What would you like to work on today?`,
                    timestamp: new Date()
                }]);
            } catch (error) {
                console.error('Error initializing session:', error);
            }
        };

        initSession();
    }, []);

    const sendMessage = async (message) => {
        if (!message.trim() || !sessionId) return;

        // Add user message
        const userMessage = {
            role: 'user',
            content: message,
            timestamp: new Date()
        };

        setMessages(prev => [...prev, userMessage]);
        setIsLoading(true);

        try {
            const response = await chatService.sendMessage(message, sessionId, learnerId);

            // Update learner ID if returned
            if (response.learner_id && !learnerId) {
                setLearnerId(response.learner_id);
                localStorage.setItem('learner_id', response.learner_id);
            }

            // Add assistant response
            const assistantMessage = {
                role: 'assistant',
                content: response.response,
                intent: response.intent,
                timestamp: new Date()
            };

            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            console.error('Error sending message:', error);

            // Add error message
            const errorMessage = {
                role: 'assistant',
                content: 'Sorry, I encountered an error. Please make sure the backend server is running and try again.',
                timestamp: new Date(),
                isError: true
            };

            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    const clearChat = () => {
        setMessages([]);
        localStorage.removeItem('sessionId');
        localStorage.removeItem('learner_id');
        setSessionId(null);
        setLearnerId(null);
    };

    return {
        messages,
        isLoading,
        sendMessage,
        clearChat,
        sessionId,
        learnerId
    };
};

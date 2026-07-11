import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import axios from 'axios';
import { AlertTriangle, WifiOff } from 'lucide-react';
import ChatPage from './pages/ChatPage';
import AdminPage from './pages/AdminPage';
import useTheme from './hooks/useTheme';

/**
 * App Component
 * Root component setting up client routing pathways, initializing the theme manager,
 * and performing a health check against the Flask backend on initialization.
 * 
 * @component
 * @returns {React.ReactElement} The rendered application layout.
 */
export default function App() {
  // Initialize useTheme to apply correct class to html element immediately on load
  const { theme } = useTheme();

  // Backend connection status states
  const [isBackendOnline, setIsBackendOnline] = useState(true);
  const [isCheckingHealth, setIsCheckingHealth] = useState(true);

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

  // Perform backend health check on mount
  useEffect(() => {
    const checkBackendHealth = async () => {
      try {
        const res = await axios.get(`${API_URL}/health`);
        // If response is healthy, update state
        if (res.status === 200 && res.data.status === 'healthy') {
          setIsBackendOnline(true);
        } else {
          setIsBackendOnline(false);
        }
      } catch (err) {
        console.error("Backend health check failed on mount:", err);
        setIsBackendOnline(false);
      } finally {
        setIsCheckingHealth(false);
      }
    };

    checkBackendHealth();
    
    // Periodically ping health check every 15 seconds to auto-clear banner if server restarts
    const interval = setInterval(checkBackendHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <Router>
      <div className="min-h-screen flex flex-col bg-lightBg dark:bg-darkBg text-neutral-800 dark:text-neutral-100 transition-colors duration-300">
        
        {/* Offline Banner alert (renders at the very top of the application viewport) */}
        {!isCheckingHealth && !isBackendOnline && (
          <div 
            id="offline-banner"
            className="w-full bg-rose-600 dark:bg-rose-700 text-white py-2.5 px-4 text-xs font-semibold select-none flex items-center justify-center gap-2 shadow-md relative z-50 animate-fadeInUp"
          >
            <AlertTriangle className="w-4 h-4 animate-bounce" />
            <span>Backend offline — please start the server</span>
            <span className="hidden md:inline opacity-75 font-normal">
              (Connecting to {API_URL})
            </span>
          </div>
        )}

        {/* Client Router */}
        <div className="flex-grow flex flex-col overflow-hidden">
          <Routes>
            <Route path="/" element={<ChatPage />} />
            <Route path="/admin" element={<AdminPage />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
}

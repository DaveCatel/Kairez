import React from 'react';
import {createRoot} from 'react-dom/client';
import App from './App.js';
import './styles/style.css';
import './styles/react-theme.css';
import './styles/invitation-theme.css';
import './styles/guest.css';
createRoot(document.getElementById('app')).render(<App />);

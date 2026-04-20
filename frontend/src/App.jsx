import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import ConsoleViewer from './components/ConsoleViewer';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/console/:vmid" element={<ConsoleViewer />} />
      </Routes>
    </Router>
  );
}

export default App;

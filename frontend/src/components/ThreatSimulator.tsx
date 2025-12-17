import React, { useState, useEffect } from 'react';

interface SimulatorStatus {
  running: boolean;
  total_events: number;
  threat_events: number;
  current_threat_percentage: number;
  target_threat_percentage: number;
}

const ThreatSimulator: React.FC = () => {
  const [status, setStatus] = useState<SimulatorStatus>({
    running: false,
    total_events: 0,
    threat_events: 0,
    current_threat_percentage: 0,
    target_threat_percentage: 20,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchStatus = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/simulator/status', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setStatus(data);
      }
    } catch (err) {
      console.error('Failed to fetch simulator status:', err);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 2000);
    return () => clearInterval(interval);
  }, []);

  const startSimulation = async () => {
    setLoading(true);
    setError(null);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/simulator/start', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        await fetchStatus();
      } else {
        const data = await response.json();
        setError(data.detail || 'Failed to start simulation');
      }
    } catch (err) {
      setError('Failed to start simulation');
    } finally {
      setLoading(false);
    }
  };

  const stopSimulation = async () => {
    setLoading(true);
    setError(null);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/simulator/stop', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        await fetchStatus();
      } else {
        const data = await response.json();
        setError(data.detail || 'Failed to stop simulation');
      }
    } catch (err) {
      setError('Failed to stop simulation');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm p-6 border-l-4 border-purple-500">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-lg font-medium text-gray-900">Threat Simulator</h3>
          <p className="text-sm text-gray-500 mt-1">
            Generate simulated security events for testing
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <div className={`h-3 w-3 rounded-full ${status.running ? 'bg-green-500 animate-pulse' : 'bg-gray-300'}`}></div>
          <span className="text-sm font-medium text-gray-700">
            {status.running ? 'Running' : 'Stopped'}
          </span>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md">
          <p className="text-sm text-red-600">{error}</p>
        </div>
      )}

      {status.running && (
        <div className="mb-4 grid grid-cols-2 gap-4">
          <div className="p-3 bg-blue-50 rounded-md">
            <div className="text-xs text-gray-600">Total Events</div>
            <div className="text-2xl font-bold text-blue-600">{status.total_events}</div>
          </div>
          <div className="p-3 bg-red-50 rounded-md">
            <div className="text-xs text-gray-600">Threat Events</div>
            <div className="text-2xl font-bold text-red-600">{status.threat_events}</div>
          </div>
          <div className="col-span-2 p-3 bg-purple-50 rounded-md">
            <div className="text-xs text-gray-600 mb-1">Threat Percentage</div>
            <div className="flex items-center justify-between">
              <div className="text-lg font-bold text-purple-600">
                {status.current_threat_percentage.toFixed(1)}%
              </div>
              <div className="text-xs text-gray-500">
                Target: {status.target_threat_percentage}%
              </div>
            </div>
            <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-purple-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${Math.min(status.current_threat_percentage, 100)}%` }}
              ></div>
            </div>
          </div>
        </div>
      )}

      <div className="flex space-x-3">
        {!status.running ? (
          <button
            onClick={startSimulation}
            disabled={loading}
            className="flex-1 px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Starting...
              </span>
            ) : (
              '▶ Start Simulation'
            )}
          </button>
        ) : (
          <button
            onClick={stopSimulation}
            disabled={loading}
            className="flex-1 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Stopping...
              </span>
            ) : (
              '⏹ Stop Simulation'
            )}
          </button>
        )}
      </div>

      <div className="mt-4 pt-4 border-t border-gray-200">
        <p className="text-xs text-gray-500">
          <span className="font-medium">Note:</span> The simulator generates realistic login and file activity events 
          including both normal and suspicious behaviors for testing the detection system.
        </p>
      </div>
    </div>
  );
};

export default ThreatSimulator;

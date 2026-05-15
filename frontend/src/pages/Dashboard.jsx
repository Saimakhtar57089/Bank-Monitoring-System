import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import api from '../api/axios';
import RiskBadge from '../components/RiskBadge';

const Dashboard = () => {
  const [summary, setSummary] = useState(null);
  const [trends, setTrends] = useState([]);
  const [recentAlerts, setRecentAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [summaryRes, trendsRes, alertsRes] = await Promise.all([
        api.get('/analytics/summary'),
        api.get('/analytics/trends'),
        api.get('/alerts?limit=10'),
      ]);
      setSummary(summaryRes.data);
      setTrends(trendsRes.data);
      setRecentAlerts(alertsRes.data);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDismiss = async (alertId) => {
    try {
      await api.patch(`/alerts/${alertId}`, { status: 'dismissed' });
      fetchData();
    } catch (error) {
      console.error('Failed to dismiss alert:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading...</div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-800">Dashboard</h1>
      </div>

      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-600">Total Transactions</p>
            <p className="text-3xl font-bold text-gray-800 mt-2">
              {summary.total_transactions_last_7_days}
            </p>
            <p className="text-xs text-gray-500 mt-1">Last 7 days</p>
          </div>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-600">Open Alerts</p>
            <p className="text-3xl font-bold text-yellow-600 mt-2">
              {summary.total_alerts_last_7_days}
            </p>
            <p className="text-xs text-gray-500 mt-1">Last 7 days</p>
          </div>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-600">Flagged Rate</p>
            <p className="text-3xl font-bold text-orange-600 mt-2">
              {summary.flagged_rate.toFixed(1)}%
            </p>
          </div>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-600">Avg Risk Score</p>
            <p className="text-3xl font-bold text-red-600 mt-2">
              {summary.avg_risk_score.toFixed(1)}
            </p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">Alert Trends</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trends}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="low" stroke="#10b981" />
              <Line type="monotone" dataKey="medium" stroke="#f59e0b" />
              <Line type="monotone" dataKey="high" stroke="#f97316" />
              <Line type="monotone" dataKey="critical" stroke="#ef4444" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">Recent Alerts</h2>
          <div className="space-y-3">
            {recentAlerts.map((alert) => (
              <div key={alert.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-800">
                    {alert.transaction?.merchant || 'Unknown'} - ₹{(alert.transaction?.amount / 100).toFixed(2)}
                  </p>
                  <p className="text-sm text-gray-500">{alert.transaction?.account_id}</p>
                </div>
                <div className="flex items-center gap-3">
                  <RiskBadge score={alert.risk_score} severity={alert.severity} />
                  <button
                    onClick={() => handleDismiss(alert.id)}
                    className="text-sm text-gray-500 hover:text-gray-700"
                  >
                    Dismiss
                  </button>
                </div>
              </div>
            ))}
          </div>
          <Link
            to="/alerts"
            className="mt-4 inline-block text-blue-600 hover:text-blue-800 font-medium"
          >
            View all alerts →
          </Link>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

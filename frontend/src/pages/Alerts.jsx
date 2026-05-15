import React, { useState, useEffect } from 'react';
import api from '../api/axios';
import RiskBadge from '../components/RiskBadge';

const Alerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ severity: '', status: '' });
  const [selectedAlert, setSelectedAlert] = useState(null);

  useEffect(() => {
    fetchAlerts();
  }, [filters]);

  const fetchAlerts = async () => {
    try {
      let url = '/alerts';
      const params = new URLSearchParams();
      if (filters.severity) params.append('severity', filters.severity);
      if (filters.status) params.append('status', filters.status);
      if (params.toString()) url += `?${params.toString()}`;
      
      const response = await api.get(url);
      setAlerts(response.data);
    } catch (error) {
      console.error('Failed to fetch alerts:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (alertId, status) => {
    try {
      await api.patch(`/alerts/${alertId}`, { status });
      fetchAlerts();
      if (selectedAlert?.id === alertId) {
        setSelectedAlert({ ...selectedAlert, status });
      }
    } catch (error) {
      console.error('Failed to update alert:', error);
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
    <div className="p-6">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Alerts</h1>

      <div className="flex gap-4 mb-6">
        <select
          value={filters.severity}
          onChange={(e) => setFilters({ ...filters, severity: e.target.value })}
          className="px-4 py-2 border rounded-lg"
        >
          <option value="">All Severities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>
        </select>
        <select
          value={filters.status}
          onChange={(e) => setFilters({ ...filters, status: e.target.value })}
          className="px-4 py-2 border rounded-lg"
        >
          <option value="">All Statuses</option>
          <option value="open">Open</option>
          <option value="reviewing">Reviewing</option>
          <option value="dismissed">Dismissed</option>
          <option value="escalated">Escalated</option>
        </select>
      </div>

      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Transaction
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Account
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Risk
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {alerts.map((alert) => (
              <tr
                key={alert.id}
                className="hover:bg-gray-50 cursor-pointer"
                onClick={() => setSelectedAlert(alert)}
              >
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="text-sm font-medium text-gray-900">
                    {alert.transaction?.merchant}
                  </div>
                  <div className="text-sm text-gray-500">
                    ₹{(alert.transaction?.amount / 100).toFixed(2)}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {alert.transaction?.account_id}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <RiskBadge score={alert.risk_score} severity={alert.severity} />
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <select
                    value={alert.status}
                    onChange={(e) => {
                      e.stopPropagation();
                      handleStatusChange(alert.id, e.target.value);
                    }}
                    className="px-2 py-1 border rounded text-sm"
                  >
                    <option value="open">Open</option>
                    <option value="reviewing">Reviewing</option>
                    <option value="dismissed">Dismissed</option>
                    <option value="escalated">Escalated</option>
                  </select>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                  <button className="text-blue-600 hover:text-blue-900">Details</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selectedAlert && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-bold text-gray-800">Alert Details</h2>
                <button
                  onClick={() => setSelectedAlert(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ✕
                </button>
              </div>
              <div className="space-y-4">
                <div>
                  <p className="text-sm text-gray-600">Alert Type</p>
                  <p className="text-lg font-medium">{selectedAlert.alert_type}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Risk Score</p>
                  <RiskBadge score={selectedAlert.risk_score} severity={selectedAlert.severity} />
                </div>
                {selectedAlert.transaction && (
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <p className="text-sm text-gray-600 mb-2">Transaction Details</p>
                    <p>Merchant: {selectedAlert.transaction.merchant}</p>
                    <p>Amount: ₹{(selectedAlert.transaction.amount / 100).toFixed(2)}</p>
                    <p>Account: {selectedAlert.transaction.account_id}</p>
                    <p>Country: {selectedAlert.transaction.country}</p>
                    <p>Date: {new Date(selectedAlert.transaction.timestamp).toLocaleString()}</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Alerts;

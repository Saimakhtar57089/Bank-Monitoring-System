import React, { useState, useEffect } from 'react';
import api from '../api/axios';

const Cases = () => {
  const [cases, setCases] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [newCase, setNewCase] = useState({ title: '', description: '', alert_ids: [] });
  const [editingCase, setEditingCase] = useState(null);

  useEffect(() => {
    fetchCases();
    fetchAlerts();
  }, []);

  const fetchCases = async () => {
    try {
      const response = await api.get('/cases');
      setCases(response.data);
    } catch (error) {
      console.error('Failed to fetch cases:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAlerts = async () => {
    try {
      const response = await api.get('/alerts');
      setAlerts(response.data);
    } catch (error) {
      console.error('Failed to fetch alerts:', error);
    }
  };

  const handleCreateCase = async (e) => {
    e.preventDefault();
    try {
      await api.post('/cases', newCase);
      setShowCreateModal(false);
      setNewCase({ title: '', description: '', alert_ids: [] });
      fetchCases();
    } catch (error) {
      console.error('Failed to create case:', error);
    }
  };

  const handleUpdateCase = async (e) => {
    e.preventDefault();
    try {
      await api.patch(`/cases/${editingCase.id}`, editingCase);
      setShowEditModal(false);
      setEditingCase(null);
      fetchCases();
    } catch (error) {
      console.error('Failed to update case:', error);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      open: 'bg-yellow-100 text-yellow-800',
      investigating: 'bg-blue-100 text-blue-800',
      closed: 'bg-green-100 text-green-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getLinkedAlerts = (alertIds) => {
    return alerts.filter(a => alertIds?.includes(a.id));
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
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Cases</h1>
        <button
          onClick={() => setShowCreateModal(true)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
        >
          + Create Case
        </button>
      </div>

      <div className="grid gap-4">
        {cases.map((caseItem) => (
          <div key={caseItem.id} className="bg-white rounded-xl shadow-sm p-6">
            <div className="flex justify-between items-start mb-4">
              <div>
                <h3 className="text-xl font-semibold text-gray-800">{caseItem.title}</h3>
                <p className="text-gray-600 mt-1">{caseItem.description}</p>
              </div>
              <div className="flex items-center gap-3">
                <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getStatusColor(caseItem.status)}`}>
                  {caseItem.status}
                </span>
                <button
                  onClick={() => {
                    setEditingCase({ ...caseItem });
                    setShowEditModal(true);
                  }}
                  className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                >
                  View/Edit
                </button>
              </div>
            </div>
            <div className="flex gap-4 text-sm text-gray-500 mb-3">
              <span>Alert IDs: {caseItem.alert_ids?.join(', ') || 'None'}</span>
              <span>Created: {new Date(caseItem.created_at).toLocaleDateString()}</span>
              {caseItem.updated_at && (
                <span>Updated: {new Date(caseItem.updated_at).toLocaleDateString()}</span>
              )}
            </div>
            {caseItem.notes && (
              <div className="mt-2 p-3 bg-gray-50 rounded-lg">
                <span className="text-sm font-medium text-gray-700">Notes: </span>
                <span className="text-sm text-gray-600">{caseItem.notes}</span>
              </div>
            )}
          </div>
        ))}
      </div>

      {showCreateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-lg w-full">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-bold text-gray-800">Create Case</h2>
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ✕
                </button>
              </div>
              <form onSubmit={handleCreateCase} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Title</label>
                  <input
                    type="text"
                    value={newCase.title}
                    onChange={(e) => setNewCase({ ...newCase, title: e.target.value })}
                    className="w-full px-4 py-2 border rounded-lg"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Description</label>
                  <textarea
                    value={newCase.description}
                    onChange={(e) => setNewCase({ ...newCase, description: e.target.value })}
                    className="w-full px-4 py-2 border rounded-lg"
                    rows={3}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Alert IDs (comma separated)</label>
                  <input
                    type="text"
                    value={newCase.alert_ids?.join(', ') || ''}
                    onChange={(e) => setNewCase({ ...newCase, alert_ids: e.target.value.split(',').map(n => parseInt(n.trim())).filter(n => !isNaN(n)) })}
                    className="w-full px-4 py-2 border rounded-lg"
                    placeholder="1, 2, 3"
                  />
                </div>
                <div className="flex justify-end gap-3 mt-6">
                  <button
                    type="button"
                    onClick={() => setShowCreateModal(false)}
                    className="px-4 py-2 border rounded-lg hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                  >
                    Create
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      {showEditModal && editingCase && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50 overflow-y-auto">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full my-4">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-bold text-gray-800">Case Details</h2>
                <button
                  onClick={() => setShowEditModal(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ✕
                </button>
              </div>
              <form onSubmit={handleUpdateCase} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Title</label>
                  <input
                    type="text"
                    value={editingCase.title}
                    onChange={(e) => setEditingCase({ ...editingCase, title: e.target.value })}
                    className="w-full px-4 py-2 border rounded-lg"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Description</label>
                  <textarea
                    value={editingCase.description || ''}
                    onChange={(e) => setEditingCase({ ...editingCase, description: e.target.value })}
                    className="w-full px-4 py-2 border rounded-lg"
                    rows={3}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Status</label>
                  <select
                    value={editingCase.status}
                    onChange={(e) => setEditingCase({ ...editingCase, status: e.target.value })}
                    className="w-full px-4 py-2 border rounded-lg"
                  >
                    <option value="open">Open</option>
                    <option value="investigating">Investigating</option>
                    <option value="closed">Closed</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Notes</label>
                  <textarea
                    value={editingCase.notes || ''}
                    onChange={(e) => setEditingCase({ ...editingCase, notes: e.target.value })}
                    className="w-full px-4 py-2 border rounded-lg"
                    rows={4}
                    placeholder="Add investigation notes..."
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Alert IDs (comma separated)</label>
                  <input
                    type="text"
                    value={editingCase.alert_ids?.join(', ') || ''}
                    onChange={(e) => setEditingCase({ ...editingCase, alert_ids: e.target.value.split(',').map(n => parseInt(n.trim())).filter(n => !isNaN(n)) })}
                    className="w-full px-4 py-2 border rounded-lg"
                    placeholder="1, 2, 3"
                  />
                </div>
                {editingCase.alert_ids?.length > 0 && (
                  <div className="p-4 bg-gray-50 rounded-lg">
                    <h4 className="font-medium text-gray-700 mb-3">Linked Alerts:</h4>
                    <div className="space-y-2">
                      {getLinkedAlerts(editingCase.alert_ids).map(alert => (
                        <div key={alert.id} className="flex items-center justify-between p-2 bg-white rounded border">
                          <div>
                            <span className="text-sm font-medium">{alert.transaction?.merchant}</span>
                            <span className="text-sm text-gray-500 ml-2">₹{(alert.transaction?.amount / 100).toFixed(2)}</span>
                          </div>
                          <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                            alert.severity === 'low' ? 'bg-green-100 text-green-800' :
                            alert.severity === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                            alert.severity === 'high' ? 'bg-orange-100 text-orange-800' :
                            'bg-red-100 text-red-800'
                          }`}>
                            {alert.risk_score} - {alert.severity}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                <div className="flex justify-end gap-3 mt-6">
                  <button
                    type="button"
                    onClick={() => setShowEditModal(false)}
                    className="px-4 py-2 border rounded-lg hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                  >
                    Save Changes
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Cases;

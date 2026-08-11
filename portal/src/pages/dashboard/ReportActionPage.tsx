import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft, CheckCircle, XCircle, AlertTriangle } from 'lucide-react';

export default function ReportActionPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    axios.get(`http://localhost:8000/api/v1/dashboard/reports/${id}`)
      .then(res => {
        setReport(res.data);
        setLoading(false);
      })
      .catch(err => {
        setError('Failed to load report details');
        setLoading(false);
      });
  }, [id]);

  const handleAction = async (action: 'approve' | 'reject') => {
    if (!window.confirm(`Are you sure you want to ${action} this report?`)) return;
    
    setActionLoading(true);
    try {
      await axios.post(`http://localhost:8000/api/v1/dashboard/reports/${id}/${action}`);
      navigate('/dashboard/reports');
    } catch (err: any) {
      setError(err.response?.data?.detail || `Failed to ${action} report`);
      setActionLoading(false);
    }
  };

  if (loading) return <div className="text-center py-20 text-slate-500">Loading report...</div>;
  if (error || !report) return <div className="text-center py-20 text-red-500">{error}</div>;

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-in fade-in duration-500">
      <div className="flex items-center space-x-4">
        <Link to="/dashboard/reports" className="p-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
          <ArrowLeft className="w-5 h-5 text-slate-600 dark:text-slate-400" />
        </Link>
        <div>
          <h1 className="text-3xl font-bold text-slate-900 dark:text-white flex items-center space-x-3">
            <span>Report #{report.id}</span>
            <span className={`px-3 py-1 text-sm rounded-full uppercase tracking-wider font-bold ${
              report.status === 'pending' ? 'bg-amber-100 dark:bg-amber-500/10 text-amber-700 dark:text-amber-500' :
              report.status === 'verified' ? 'bg-green-100 dark:bg-green-500/10 text-green-700 dark:text-green-500' :
              'bg-red-100 dark:bg-red-500/10 text-red-700 dark:text-red-500'
            }`}>
              {report.status}
            </span>
          </h1>
        </div>
      </div>

      <div className="bg-white dark:bg-slate-900 p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-8">
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-1">
            <p className="text-sm font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Indicator Type</p>
            <p className="text-lg font-medium text-slate-900 dark:text-white capitalize">{report.report_type}</p>
          </div>
          <div className="space-y-1">
            <p className="text-sm font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Date Submitted</p>
            <p className="text-lg font-medium text-slate-900 dark:text-white">{new Date(report.created_at).toLocaleString()}</p>
          </div>
        </div>

        <div className="space-y-1">
          <p className="text-sm font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Target Indicator</p>
          <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800">
            <p className="font-mono text-slate-900 dark:text-slate-200 break-all">{report.url}</p>
          </div>
        </div>

        {report.description && (
          <div className="space-y-1">
            <p className="text-sm font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Description</p>
            <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800">
              <p className="text-slate-700 dark:text-slate-300">{report.description}</p>
            </div>
          </div>
        )}

        {report.blockchain_tx_hash && (
          <div className="space-y-1">
            <p className="text-sm font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-widest flex items-center gap-2">
              On-Chain Record <span className="inline-flex items-center gap-1 text-green-600 dark:text-green-500 text-xs font-bold bg-green-100 dark:bg-green-500/10 px-2 py-0.5 rounded-full"><CheckCircle className="w-3 h-3" /> Verified</span>
            </p>
            <div className="p-4 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800 flex items-center justify-between">
              <p className="font-mono text-sm text-slate-600 dark:text-slate-400 break-all">{report.blockchain_tx_hash}</p>
            </div>
          </div>
        )}

        {/* Action Area */}
        {report.status === 'pending' && (
          <div className="pt-8 border-t border-slate-200 dark:border-slate-800">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-4">Investigator Actions</h3>
            <div className="flex flex-col sm:flex-row gap-4">
              <button
                onClick={() => handleAction('approve')}
                disabled={actionLoading}
                className="flex-1 py-4 bg-green-600 text-white font-bold rounded-xl hover:bg-green-700 focus:ring-4 focus:ring-green-500/30 transition-all flex justify-center items-center space-x-2 disabled:opacity-50"
              >
                <CheckCircle className="w-5 h-5" />
                <span>Verify & Add to Signatures</span>
              </button>
              
              <button
                onClick={() => handleAction('reject')}
                disabled={actionLoading}
                className="flex-1 py-4 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 font-bold rounded-xl hover:bg-slate-200 dark:hover:bg-slate-700 transition-all flex justify-center items-center space-x-2 disabled:opacity-50"
              >
                <XCircle className="w-5 h-5" />
                <span>Reject Report</span>
              </button>
            </div>
            <p className="text-sm text-slate-500 mt-4 flex items-start space-x-2">
              <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
              <span>Verifying this report will immediately add it to the global signature database, blocking it for all users. Ensure thorough investigation before proceeding.</span>
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

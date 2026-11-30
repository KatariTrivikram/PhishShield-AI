import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { ShieldAlert, CheckCircle, XCircle, FileWarning, Database } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function DashboardOverviewPage() {
  const [stats, setStats] = useState<any>(null);

  useEffect(() => {
    axios.get('http://localhost:8000/api/v1/dashboard/stats').then(res => {
      setStats(res.data);
    });
  }, []);

  if (!stats) return null;

  return (
    <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 dark:text-white">Dashboard Overview</h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">Real-time statistics and review queue</p>
        </div>
        <Link 
          to="/dashboard/reports" 
          className="px-5 py-2.5 bg-blue-600 text-white font-medium rounded-xl hover:bg-blue-700 transition-colors shadow-sm"
        >
          View Queue
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Reports */}
        <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-slate-500 dark:text-slate-400 font-medium">Total Reports</h3>
            <div className="p-2 bg-blue-50 dark:bg-blue-500/10 rounded-lg text-blue-600 dark:text-blue-500">
              <FileWarning className="w-5 h-5" />
            </div>
          </div>
          <p className="text-4xl font-bold text-slate-900 dark:text-white">{stats.reports.total}</p>
        </div>

        {/* Pending */}
        <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-slate-500 dark:text-slate-400 font-medium">Pending Review</h3>
            <div className="p-2 bg-amber-50 dark:bg-amber-500/10 rounded-lg text-amber-600 dark:text-amber-500">
              <ShieldAlert className="w-5 h-5" />
            </div>
          </div>
          <p className="text-4xl font-bold text-slate-900 dark:text-white">{stats.reports.pending}</p>
        </div>

        {/* Verified */}
        <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-slate-500 dark:text-slate-400 font-medium">Verified</h3>
            <div className="p-2 bg-green-50 dark:bg-green-500/10 rounded-lg text-green-600 dark:text-green-500">
              <CheckCircle className="w-5 h-5" />
            </div>
          </div>
          <p className="text-4xl font-bold text-slate-900 dark:text-white">{stats.reports.verified}</p>
        </div>

        {/* Rejected */}
        <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-slate-500 dark:text-slate-400 font-medium">Rejected</h3>
            <div className="p-2 bg-red-50 dark:bg-red-500/10 rounded-lg text-red-600 dark:text-red-500">
              <XCircle className="w-5 h-5" />
            </div>
          </div>
          <p className="text-4xl font-bold text-slate-900 dark:text-white">{stats.reports.rejected}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <div className="flex items-center space-x-3 mb-6">
            <Database className="w-5 h-5 text-indigo-600 dark:text-indigo-500" />
            <h3 className="font-semibold text-slate-900 dark:text-white">Signature Database</h3>
          </div>
          <div className="space-y-4">
            <div className="flex justify-between items-center pb-4 border-b border-slate-100 dark:border-slate-800">
              <span className="text-slate-500 dark:text-slate-400">Total Signatures</span>
              <span className="font-bold text-slate-900 dark:text-white">{stats.signatures.total}</span>
            </div>
            <div className="flex justify-between items-center pb-4 border-b border-slate-100 dark:border-slate-800">
              <span className="text-slate-500 dark:text-slate-400">Auto High-Confidence</span>
              <span className="font-bold text-slate-900 dark:text-white">{stats.signatures.auto_high_confidence}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-slate-500 dark:text-slate-400">Investigator Verified</span>
              <span className="font-bold text-slate-900 dark:text-white">{stats.signatures.investigator_verified}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

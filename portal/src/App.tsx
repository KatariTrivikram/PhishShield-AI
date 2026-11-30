import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { Shield, FileWarning, Search, Activity, Info, Sun, Moon } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import LookupPage from './pages/LookupPage';
import ReportPage from './pages/ReportPage';
import StatusPage from './pages/StatusPage';
import LoginPage from './pages/dashboard/LoginPage';
import DashboardOverviewPage from './pages/dashboard/DashboardOverviewPage';
import ReviewQueuePage from './pages/dashboard/ReviewQueuePage';
import ReportActionPage from './pages/dashboard/ReportActionPage';
import { ThemeProvider, useTheme } from './contexts/ThemeContext';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';

function AppContent() {
  const location = useLocation();
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50 flex flex-col font-sans selection:bg-blue-600 selection:text-white transition-colors duration-200">
      {/* Navigation */}
      <nav className="bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center space-x-3 group">
            <div className="bg-blue-100 dark:bg-blue-900/30 p-2 rounded-xl group-hover:bg-blue-200 dark:group-hover:bg-blue-800/40 transition-colors">
              <Shield className="w-6 h-6 text-blue-600 dark:text-blue-500" />
            </div>
            <span className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-50 group-hover:text-blue-600 dark:group-hover:text-blue-500 transition-colors">
              PhishShield <span className="text-blue-600 dark:text-blue-500">AI</span>
            </span>
          </Link>
          
          <div className="flex items-center space-x-2 sm:space-x-4">
            <div className="hidden sm:flex space-x-1">
              <NavLink to="/" icon={<Search className="w-4 h-4" />} text="Lookup" />
              <NavLink to="/report" icon={<FileWarning className="w-4 h-4" />} text="Report" />
              <NavLink to="/status" icon={<Activity className="w-4 h-4" />} text="Status" />
              <div className="w-px h-4 bg-slate-200 dark:bg-slate-700 mx-2 self-center hidden sm:block"></div>
              <NavLink to="/dashboard" icon={<Shield className="w-4 h-4" />} text="Dashboard" />
            </div>
            
            <div className="h-6 w-px bg-slate-200 dark:bg-slate-700 hidden sm:block"></div>
            
            <button
              onClick={toggleTheme}
              className="p-2 rounded-lg text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors cursor-pointer"
              aria-label="Toggle Theme"
            >
              {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </button>
          </div>
        </div>
      </nav>

      {/* Main Content with Route Transitions */}
      <main className="flex-1 max-w-6xl w-full mx-auto p-4 md:p-8 flex flex-col">
        <AnimatePresence mode="wait">
          <Routes location={location} key={location.pathname}>
            <Route path="/" element={<PageTransition><LookupPage /></PageTransition>} />
            <Route path="/report" element={<PageTransition><ReportPage /></PageTransition>} />
            <Route path="/status" element={<PageTransition><StatusPage /></PageTransition>} />
            
            <Route path="/dashboard/login" element={<PageTransition><LoginPage /></PageTransition>} />
            <Route path="/dashboard" element={
              <ProtectedRoute><PageTransition><DashboardOverviewPage /></PageTransition></ProtectedRoute>
            } />
            <Route path="/dashboard/reports" element={
              <ProtectedRoute><PageTransition><ReviewQueuePage /></PageTransition></ProtectedRoute>
            } />
            <Route path="/dashboard/reports/:id" element={
              <ProtectedRoute><PageTransition><ReportActionPage /></PageTransition></ProtectedRoute>
            } />
          </Routes>
        </AnimatePresence>
      </main>

      {/* Footer */}
      <footer className="bg-white dark:bg-slate-900 border-t border-slate-200 dark:border-slate-800 py-8 mt-12">
        <div className="max-w-6xl mx-auto px-4 flex flex-col md:flex-row items-center justify-between text-sm text-slate-500 dark:text-slate-400">
          <div className="flex items-center space-x-2 mb-4 md:mb-0">
            <Shield className="w-5 h-5 text-blue-600 dark:text-blue-500" />
            <span className="font-semibold text-slate-900 dark:text-slate-300">PhishShield Security</span>
          </div>
          
          <div className="flex space-x-6">
            <a href="#" className="hover:text-slate-900 dark:hover:text-slate-50 transition-colors flex items-center space-x-1">
              <Info className="w-4 h-4" />
              <span>About</span>
            </a>
            <a href="#" className="hover:text-slate-900 dark:hover:text-slate-50 transition-colors flex items-center space-x-1">
              <span>GitHub</span>
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <AppContent />
      </AuthProvider>
    </ThemeProvider>
  );
}

function NavLink({ to, icon, text }: { to: string, icon: React.ReactNode, text: string }) {
  const location = useLocation();
  const isActive = location.pathname === to;
  
  return (
    <Link 
      to={to} 
      className={`flex items-center space-x-1.5 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200
        ${isActive 
          ? 'bg-blue-50 dark:bg-blue-500/10 text-blue-700 dark:text-blue-400' 
          : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-slate-50'}`}
    >
      {icon}
      <span className="hidden sm:inline">{text}</span>
    </Link>
  );
}

function PageTransition({ children }: { children: React.ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      transition={{ duration: 0.2 }}
      className="flex-1 flex flex-col"
    >
      {children}
    </motion.div>
  );
}

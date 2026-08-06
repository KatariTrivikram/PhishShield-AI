import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { Shield, FileWarning, Search, Activity, Info } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import LookupPage from './pages/LookupPage';
import ReportPage from './pages/ReportPage';
import StatusPage from './pages/StatusPage';

function App() {
  const location = useLocation();

  return (
    <div className="min-h-screen bg-[#0B1120] text-[#F8FAFC] flex flex-col font-sans selection:bg-[#2563EB] selection:text-white">
      {/* Navigation */}
      <nav className="bg-[#111827]/80 backdrop-blur-md border-b border-white/5 sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center space-x-3 group">
            <div className="bg-[#2563EB]/10 p-2 rounded-xl group-hover:bg-[#2563EB]/20 transition-colors">
              <Shield className="w-6 h-6 text-[#06B6D4]" />
            </div>
            <span className="text-xl font-bold tracking-tight text-white group-hover:text-[#06B6D4] transition-colors">
              PhishShield <span className="text-[#06B6D4]">AI</span>
            </span>
          </Link>
          
          <div className="flex space-x-1 sm:space-x-2">
            <NavLink to="/" icon={<Search className="w-4 h-4" />} text="Lookup" />
            <NavLink to="/report" icon={<FileWarning className="w-4 h-4" />} text="Report" />
            <NavLink to="/status" icon={<Activity className="w-4 h-4" />} text="Status" />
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
          </Routes>
        </AnimatePresence>
      </main>

      {/* Footer */}
      <footer className="bg-[#111827] border-t border-white/5 py-8 mt-12">
        <div className="max-w-6xl mx-auto px-4 flex flex-col md:flex-row items-center justify-between text-sm text-slate-400">
          <div className="flex items-center space-x-2 mb-4 md:mb-0">
            <Shield className="w-5 h-5 text-[#2563EB]" />
            <span className="font-semibold text-slate-300">PhishShield Security</span>
          </div>
          
          <div className="flex space-x-6">
            <a href="#" className="hover:text-white transition-colors flex items-center space-x-1">
              <Info className="w-4 h-4" />
              <span>About</span>
            </a>
            <a href="#" className="hover:text-white transition-colors flex items-center space-x-1">
              <span>GitHub</span>
            </a>
          </div>
        </div>
      </footer>
    </div>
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
          ? 'bg-[#2563EB]/10 text-[#06B6D4]' 
          : 'text-slate-400 hover:bg-white/5 hover:text-slate-200'}`}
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
      transition={{ duration: 0.3 }}
      className="flex-1 flex flex-col"
    >
      {children}
    </motion.div>
  );
}

export default App;

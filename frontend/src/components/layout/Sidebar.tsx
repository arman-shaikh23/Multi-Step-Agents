import { NavLink } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Home,
  FlaskConical,
  Brain,
  BookOpen,
  BarChart3,
  Settings,
  Moon,
  Sun,
  Cpu,
} from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';

const navItems = [
  { to: '/', icon: Home, label: 'Home' },
  { to: '/playground', icon: FlaskConical, label: 'Playground' },
  { to: '/memory', icon: Brain, label: 'Memory' },
  { to: '/knowledge', icon: BookOpen, label: 'Knowledge' },
  { to: '/metrics', icon: BarChart3, label: 'Metrics' },
  { to: '/settings', icon: Settings, label: 'Settings' },
];

export default function Sidebar() {
  const { theme, toggleTheme } = useTheme();

  return (
    <aside className="hidden md:flex fixed left-0 top-0 h-full w-64 glass border-r border-white/10 z-50 flex-col">
      <div className="p-6 border-b border-white/10">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-brand-600/20">
            <Cpu className="w-6 h-6 text-brand-500" />
          </div>
          <div>
            <h1 className="font-bold text-lg leading-tight">Agent Framework</h1>
            <p className="text-xs text-gray-500 dark:text-gray-400">Lab v1.0</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 p-4 space-y-1">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${
                isActive
                  ? 'bg-brand-600/15 text-brand-600 dark:text-brand-400 font-medium'
                  : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800/50'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <Icon className="w-5 h-5" />
                <span>{label}</span>
                {isActive && (
                  <motion.div
                    layoutId="activeNav"
                    className="absolute left-0 w-1 h-8 bg-brand-500 rounded-r-full"
                  />
                )}
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-white/10">
        <button
          onClick={toggleTheme}
          className="w-full flex items-center justify-center gap-2 px-4 py-3 rounded-xl glass hover:bg-white/90 dark:hover:bg-gray-800/90 transition-all"
        >
          {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
          <span>{theme === 'dark' ? 'Light Mode' : 'Dark Mode'}</span>
        </button>
      </div>
    </aside>
  );
}

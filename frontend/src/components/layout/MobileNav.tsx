import { NavLink } from 'react-router-dom';
import { Home, FlaskConical, Brain, BookOpen, BarChart3, Settings } from 'lucide-react';

const navItems = [
  { to: '/', icon: Home, label: 'Home' },
  { to: '/playground', icon: FlaskConical, label: 'Play' },
  { to: '/memory', icon: Brain, label: 'Memory' },
  { to: '/knowledge', icon: BookOpen, label: 'Docs' },
  { to: '/metrics', icon: BarChart3, label: 'Stats' },
  { to: '/settings', icon: Settings, label: 'Settings' },
];

export default function MobileNav() {
  return (
    <nav className="md:hidden fixed bottom-0 left-0 right-0 glass border-t border-white/10 z-50 px-2 py-2">
      <div className="flex justify-around">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex flex-col items-center gap-0.5 px-2 py-1 rounded-lg text-xs ${
                isActive ? 'text-brand-600 dark:text-brand-400' : 'text-gray-500'
              }`
            }
          >
            <Icon className="w-5 h-5" />
            <span>{label}</span>
          </NavLink>
        ))}
      </div>
    </nav>
  );
}

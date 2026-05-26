import React from 'react';
import { Link, useNavigate, useLocation, Outlet } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Calendar, BarChart3, LogOut, ExternalLink } from 'lucide-react';
import { Button } from '../components/ui/button';

export const AdminLayout = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = async () => {
    await logout();
    navigate('/admin');
  };

  const menuItems = [
    { name: 'Dashboard', path: '/admin', icon: BarChart3, testId: 'admin-nav-dashboard' },
    { name: 'Pertandingan', path: '/admin/matches', icon: Calendar, testId: 'admin-nav-matches' },
  ];

  return (
    <div className="flex h-screen bg-[#0A0A0A]">
      <aside className="w-64 bg-[#0A0A0A] border-r border-white/10 flex flex-col">
        <div className="p-6 border-b border-white/10">
          <Link to="/admin" className="flex items-center space-x-3">
            <img src="/pokerboya-logo.png" alt="PokerBoya" className="h-10 w-auto" />
          </Link>
          <p className="text-xs text-[#A0A0AB] mt-3 truncate">{user?.email}</p>
        </div>

        <nav className="flex-1 p-4 space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                data-testid={item.testId}
                className={`flex items-center space-x-3 px-4 py-3 rounded-sm transition-colors ${
                  isActive
                    ? 'bg-[#1C1C26] text-[#39FF14] border-l-2 border-[#39FF14]'
                    : 'text-[#A0A0AB] hover:bg-white/5 hover:text-white'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span className="font-bold uppercase text-sm tracking-tight">{item.name}</span>
              </Link>
            );
          })}

          <a
            href="/"
            target="_blank"
            rel="noopener noreferrer"
            data-testid="admin-nav-public"
            className="flex items-center space-x-3 px-4 py-3 rounded-sm text-[#A0A0AB] hover:bg-white/5 hover:text-white transition-colors"
          >
            <ExternalLink className="w-5 h-5" />
            <span className="font-bold uppercase text-sm tracking-tight">Lihat Public</span>
          </a>
        </nav>

        <div className="p-4 border-t border-white/10">
          <Button
            data-testid="admin-logout-button"
            onClick={handleLogout}
            className="w-full bg-transparent border border-white/20 text-white font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-white/10 transition-colors focus:ring-2 focus:ring-white/50 flex items-center justify-center space-x-2"
          >
            <LogOut className="w-5 h-5" />
            <span>Logout</span>
          </Button>
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto">
        <Outlet />
      </main>
    </div>
  );
};

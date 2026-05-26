import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Trophy } from 'lucide-react';

export const Header = () => {
  const location = useLocation();
  const tabs = [
    { name: 'Fixtures', path: '/', testId: 'tab-fixtures' },
    { name: 'Results', path: '/results', testId: 'tab-results' },
    { name: 'Standings', path: '/standings', testId: 'tab-standings' },
    { name: 'Knockout', path: '/knockout', testId: 'tab-knockout' },
  ];

  return (
    <header className="backdrop-blur-xl bg-[#0A0A0A]/80 border-b border-white/10 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between py-4">
          <Link to="/" className="flex items-center space-x-3" data-testid="logo-link">
            <Trophy className="w-8 h-8 text-[#39FF14]" />
            <h1 className="text-2xl sm:text-3xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed']">
              WC26 TRACKER
            </h1>
          </Link>
          <Link
            to="/login"
            className="text-sm font-bold uppercase tracking-tight text-[#A0A0AB] hover:text-white transition-colors"
            data-testid="login-link"
          >
            Admin
          </Link>
        </div>
        <nav className="flex space-x-8 border-b border-white/10 w-full overflow-x-auto hide-scrollbar pb-0">
          {tabs.map((tab) => (
            <Link
              key={tab.path}
              to={tab.path}
              data-testid={tab.testId}
              className={`py-4 uppercase font-bold tracking-tight whitespace-nowrap transition-colors ${
                location.pathname === tab.path
                  ? 'text-[#39FF14] border-b-2 border-[#39FF14]'
                  : 'text-[#A0A0AB] hover:text-white'
              }`}
            >
              {tab.name}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
};
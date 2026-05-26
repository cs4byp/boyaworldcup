import React from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Login } from '../pages/Login';

export const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-[#0A0A0A]">
        <div className="text-[#39FF14] text-xl font-bold uppercase">Loading...</div>
      </div>
    );
  }

  if (!user) {
    return <Login />;
  }

  return children;
};

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Lock, Mail } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';

export const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    const result = await login(email, password);
    setLoading(false);

    if (result.success) {
      navigate('/admin');
    } else {
      setError(result.error);
    }
  };

  return (
    <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="flex justify-center mb-4">
            <img src="/pokerboya-logo.png" alt="PokerBoya" className="h-20 w-auto" />
          </div>
          <h1 className="text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed'] mb-2">
            POKERBOYA ADMIN
          </h1>
          <p className="text-[#A0A0AB]">Masuk untuk mengelola data Piala Dunia</p>
        </div>

        <div className="bg-[#12121A] border border-white/10 rounded-sm p-8">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="space-y-2">
              <Label htmlFor="email" className="text-white font-bold uppercase text-xs tracking-wider">
                Email
              </Label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-[#A0A0AB]" />
                <Input
                  id="email"
                  data-testid="login-email-input"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="pl-10 bg-black border-white/20 text-white focus:border-[#39FF14]/50"
                  placeholder="admin@worldcup.com"
                  required
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="password" className="text-white font-bold uppercase text-xs tracking-wider">
                Password
              </Label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-[#A0A0AB]" />
                <Input
                  id="password"
                  data-testid="login-password-input"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="pl-10 bg-black border-white/20 text-white focus:border-[#39FF14]/50"
                  placeholder="••••••••"
                  required
                />
              </div>
            </div>

            {error && (
              <div data-testid="login-error-message" className="bg-[#FF3B30]/10 border border-[#FF3B30]/50 rounded-sm p-3">
                <p className="text-[#FF3B30] text-sm">{error}</p>
              </div>
            )}

            <Button
              type="submit"
              data-testid="login-submit-button"
              disabled={loading}
              className="w-full bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-[#32E612] transition-colors focus:ring-2 focus:ring-white/50 disabled:opacity-50"
            >
              {loading ? 'Loading...' : 'Login'}
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
};
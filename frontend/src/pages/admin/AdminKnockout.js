import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Plus, Edit, Trash2, Save, X } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const AdminKnockout = () => {
  const [knockout, setKnockout] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    round: 'Round of 16',
    home_team: '',
    away_team: '',
    home_score: null,
    away_score: null,
    status: 'scheduled',
    match_number: 1
  });

  useEffect(() => {
    fetchKnockout();
  }, []);

  const fetchKnockout = async () => {
    try {
      const { data } = await axios.get(`${API}/knockout`, { withCredentials: true });
      setKnockout(data);
    } catch (error) {
      toast.error('Gagal memuat data knockout');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const submitData = {
        ...formData,
        home_score: formData.home_score === '' || formData.home_score === null ? null : parseInt(formData.home_score),
        away_score: formData.away_score === '' || formData.away_score === null ? null : parseInt(formData.away_score),
        status: (formData.home_score !== null && formData.away_score !== null) ? 'finished' : 'scheduled'
      };
      
      if (editingId) {
        await axios.put(`${API}/knockout/${editingId}`, submitData, { withCredentials: true });
        toast.success('Knockout berhasil diupdate');
      } else {
        await axios.post(`${API}/knockout`, submitData, { withCredentials: true });
        toast.success('Knockout berhasil ditambahkan');
      }
      resetForm();
      fetchKnockout();
    } catch (error) {
      toast.error('Gagal menyimpan knockout');
    }
  };

  const handleEdit = (match) => {
    setFormData(match);
    setEditingId(match.id);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Yakin ingin menghapus match ini?')) {
      try {
        await axios.delete(`${API}/knockout/${id}`, { withCredentials: true });
        toast.success('Knockout berhasil dihapus');
        fetchKnockout();
      } catch (error) {
        toast.error('Gagal menghapus knockout');
      }
    }
  };

  const resetForm = () => {
    setFormData({
      round: 'Round of 16',
      home_team: '',
      away_team: '',
      home_score: null,
      away_score: null,
      status: 'scheduled',
      match_number: 1
    });
    setEditingId(null);
    setShowForm(false);
  };

  const groupByRound = (matches) => {
    const rounds = {
      'Round of 16': [],
      'Quarter Final': [],
      'Semi Final': [],
      '3rd Place': [],
      'Final': []
    };
    matches.forEach((match) => {
      if (rounds[match.round]) {
        rounds[match.round].push(match);
      }
    });
    return rounds;
  };

  const groupedMatches = groupByRound(knockout);

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed']">
          Kelola Knockout
        </h1>
        <Button
          data-testid="add-knockout-button"
          onClick={() => setShowForm(!showForm)}
          className="bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-[#32E612] transition-colors focus:ring-2 focus:ring-white/50 flex items-center space-x-2"
        >
          {showForm ? <X className="w-5 h-5" /> : <Plus className="w-5 h-5" />}
          <span>{showForm ? 'Tutup' : 'Tambah Match'}</span>
        </Button>
      </div>

      {showForm && (
        <div className="bg-[#12121A] border border-white/10 rounded-sm p-6 mb-8">
          <h2 className="text-2xl font-bold uppercase text-white font-['Barlow_Condensed'] mb-6">
            {editingId ? 'Edit Knockout Match' : 'Tambah Knockout Match Baru'}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Round</Label>
              <Select value={formData.round} onValueChange={(value) => setFormData({...formData, round: value})}>
                <SelectTrigger data-testid="knockout-round-select" className="bg-black border-white/20 text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Round of 16">Round of 16</SelectItem>
                  <SelectItem value="Quarter Final">Quarter Final</SelectItem>
                  <SelectItem value="Semi Final">Semi Final</SelectItem>
                  <SelectItem value="3rd Place">3rd Place</SelectItem>
                  <SelectItem value="Final">Final</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Match Number</Label>
              <Input
                data-testid="knockout-match-number-input"
                type="number"
                value={formData.match_number}
                onChange={(e) => setFormData({...formData, match_number: parseInt(e.target.value) || 1})}
                className="bg-black border-white/20 text-white"
                min="1"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Home Team</Label>
              <Input
                data-testid="knockout-home-team-input"
                value={formData.home_team}
                onChange={(e) => setFormData({...formData, home_team: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="Team name"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Away Team</Label>
              <Input
                data-testid="knockout-away-team-input"
                value={formData.away_team}
                onChange={(e) => setFormData({...formData, away_team: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="Team name"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Home Score (Optional)</Label>
              <Input
                data-testid="knockout-home-score-input"
                type="number"
                value={formData.home_score === null ? '' : formData.home_score}
                onChange={(e) => setFormData({...formData, home_score: e.target.value === '' ? null : parseInt(e.target.value)})}
                className="bg-black border-white/20 text-white"
                min="0"
                placeholder="Leave empty for scheduled"
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Away Score (Optional)</Label>
              <Input
                data-testid="knockout-away-score-input"
                type="number"
                value={formData.away_score === null ? '' : formData.away_score}
                onChange={(e) => setFormData({...formData, away_score: e.target.value === '' ? null : parseInt(e.target.value)})}
                className="bg-black border-white/20 text-white"
                min="0"
                placeholder="Leave empty for scheduled"
              />
            </div>

            <div className="md:col-span-2 flex space-x-4">
              <Button
                type="submit"
                data-testid="knockout-submit-button"
                className="bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-[#32E612] transition-colors flex items-center space-x-2"
              >
                <Save className="w-5 h-5" />
                <span>Simpan</span>
              </Button>
              <Button
                type="button"
                onClick={resetForm}
                className="bg-transparent border border-white/20 text-white font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-white/10 transition-colors"
              >
                Batal
              </Button>
            </div>
          </form>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Object.entries(groupedMatches).map(([round, matches]) => (
          matches.length > 0 && (
            <div key={round} className="bg-[#12121A] border border-white/10 rounded-sm p-6">
              <h3 className="text-xl font-bold uppercase text-white font-['Barlow_Condensed'] mb-4">{round}</h3>
              <div className="space-y-4">
                {matches.map((match) => (
                  <div key={match.id} data-testid={`knockout-card-${match.id}`} className="bg-[#1C1C26] border border-white/10 rounded-sm p-4">
                    <div className="space-y-2 mb-3">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-bold text-white">{match.home_team}</span>
                        <span className="text-lg font-[900] text-[#39FF14]">
                          {match.home_score !== null ? match.home_score : '-'}
                        </span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-bold text-white">{match.away_team}</span>
                        <span className="text-lg font-[900] text-[#39FF14]">
                          {match.away_score !== null ? match.away_score : '-'}
                        </span>
                      </div>
                    </div>
                    <div className="flex space-x-2">
                      <Button
                        data-testid={`knockout-edit-${match.id}`}
                        size="sm"
                        onClick={() => handleEdit(match)}
                        className="flex-1 bg-white/10 text-white hover:bg-white/20 text-xs"
                      >
                        <Edit className="w-3 h-3 mr-1" /> Edit
                      </Button>
                      <Button
                        data-testid={`knockout-delete-${match.id}`}
                        size="sm"
                        onClick={() => handleDelete(match.id)}
                        className="bg-[#FF3B30]/20 text-[#FF3B30] hover:bg-[#FF3B30]/30 text-xs"
                      >
                        <Trash2 className="w-3 h-3" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )
        ))}
      </div>
    </div>
  );
};
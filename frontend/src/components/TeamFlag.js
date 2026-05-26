import React from 'react';
import { getFlagUrl } from '../data/teams';

export const TeamFlag = ({ team, size = 'md', showName = true, className = '' }) => {
  const sizeMap = {
    sm: { w: 'w-6', h: 'h-4', img: 20, text: 'text-xs' },
    md: { w: 'w-8', h: 'h-6', img: 40, text: 'text-sm' },
    lg: { w: 'w-12', h: 'h-8', img: 80, text: 'text-base' },
    xl: { w: 'w-16', h: 'h-12', img: 160, text: 'text-lg' },
  };
  const s = sizeMap[size] || sizeMap.md;
  const flagUrl = getFlagUrl(team, s.img);

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      {flagUrl ? (
        <img
          src={flagUrl}
          alt={team}
          className={`${s.w} ${s.h} object-cover border border-white/10 rounded-sm`}
          loading="lazy"
        />
      ) : (
        <div className={`${s.w} ${s.h} bg-[#1C1C26] border border-white/10 rounded-sm flex items-center justify-center`}>
          <span className="text-[#A0A0AB] text-[10px] font-bold">{team?.slice(0, 2).toUpperCase()}</span>
        </div>
      )}
      {showName && <span className={`font-bold uppercase text-white ${s.text} truncate`}>{team}</span>}
    </div>
  );
};

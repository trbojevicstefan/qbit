import React, { useState, useEffect, useRef } from 'react';
import { 
  Heart,
  Zap,
  Moon,
  Coffee,
  Sparkles,
  Dna,
  ShieldAlert,
  Droplets,
  Activity
} from 'lucide-react';

/**
 * BYTELING NURSERY: THE EVOLUTION UPDATE
 * * Implements:
 * - Deterministic frame-loop (10 FPS)
 * - Multi-stage SVGs with anchor-based props
 * - Secondary motion (Delayed physics, Squash & Stretch)
 * - Flash-animated Costume System
 */

const FPS = 10;
const FRAME_MS = 1000 / FPS;

const STATES = {
  IDLE: 'idle',
  BORED: 'bored',
  HAPPY: 'happy',
  SLEEPY: 'sleepy',
  EXCITED: 'excited',
  EATING: 'eating',
  CLEANING: 'cleaning',
  EVOLVING: 'evolving',
  CRAVING: 'craving'
};

const COSTUMES = ['none', 'wizard', 'ninja', 'astronaut'];

export default function App() {
  // Game Loop & Clock
  const [frame, setFrame] = useState(0);
  
  // Pet State
  const [level, setLevel] = useState(1);
  const [xp, setXp] = useState(0);
  const [petState, setPetState] = useState(STATES.IDLE);
  const [lastActionTime, setLastActionTime] = useState(Date.now());
  const [focusTarget, setFocusTarget] = useState(2); 
  
  // Costume State
  const [costume, setCostume] = useState('none');
  const [isFlashing, setIsFlashing] = useState(false);

  // Needs (0-100)
  const [stats, setStats] = useState({
    hunger: 60,
    energy: 80,
    fun: 50,
    hygiene: 70
  });

  const [logs, setLogs] = useState([{ id: 1, text: 'SYSTEM INITIALIZED', time: '00:00' }]);

  // --- GAME LOOP ---
  useEffect(() => {
    const loop = setInterval(() => {
      setFrame(f => (f + 1) % 10000);
    }, FRAME_MS);
    return () => clearInterval(loop);
  }, []);

  // --- LOGIC & DECAY LOOP ---
  useEffect(() => {
    const logicLoop = setInterval(() => {
      if (petState === STATES.EVOLVING) return; 

      setStats(prev => {
        const next = {
          hunger: Math.max(0, prev.hunger - 1),
          energy: Math.max(0, petState === STATES.SLEEPY ? prev.energy + 5 : prev.energy - 0.5),
          fun: Math.max(0, prev.fun - 1.5),
          hygiene: Math.max(0, prev.hygiene - 0.5)
        };
        
        // Craving Check
        if (petState === STATES.IDLE) {
          const isCraving = Object.values(next).some(val => val < 20);
          if (isCraving) setPetState(STATES.CRAVING);
        }
        
        // Boredom Check
        if (petState === STATES.IDLE && Date.now() - lastActionTime > 10000) {
          setPetState(STATES.BORED);
        }

        return next;
      });
    }, 1000);
    return () => clearInterval(logicLoop);
  }, [petState, lastActionTime]);

  // --- EVOLUTION MANAGER ---
  useEffect(() => {
    const xpRequired = level * 100;
    if (xp >= xpRequired && petState !== STATES.EVOLVING) {
      triggerEvolution();
    }
  }, [xp, level]);

  const addLog = (text) => {
    const now = new Date();
    const time = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
    setLogs(p => [{ id: Date.now(), text, time }, ...p].slice(0, 5));
  };

  const triggerEvolution = (targetLevel = level + 1) => {
    setPetState(STATES.EVOLVING);
    addLog(`WARNING: BIOMASS CRITICAL. EVOLVING TO LVL ${targetLevel}...`);
    
    setTimeout(() => {
      setLevel(targetLevel);
      setXp(0);
      setPetState(STATES.IDLE);
      setStats({ hunger: 100, energy: 100, fun: 100, hygiene: 100 });
      addLog(`SUCCESS: REACHED LEVEL ${targetLevel}!`);
    }, 3000);
  };

  const adminCycleStage = () => {
    if (petState === STATES.EVOLVING) return;
    const stageLevels = [1, 2, 4, 7, 12, 20, 48];
    const nextLevel = stageLevels.find(l => l > level) || 1;
    triggerEvolution(nextLevel);
  };

  const adminCycleCostume = () => {
    if (petState === STATES.EVOLVING) return;
    // Trigger Flash Animation
    setIsFlashing(true);
    
    // Swap costume mid-flash
    setTimeout(() => {
      setCostume(c => COSTUMES[(COSTUMES.indexOf(c) + 1) % COSTUMES.length]);
      addLog(`SYS: COSTUME EQUIPPED`);
    }, 150);
    
    // Clear Flash
    setTimeout(() => setIsFlashing(false), 400);
  };

  // --- INTERACTION HANDLERS ---
  const interact = (action, statKey, boost, focusIdx, logText) => {
    if (petState === STATES.EVOLVING) return;
    
    setPetState(action);
    setLastActionTime(Date.now());
    setFocusTarget(focusIdx);
    
    setTimeout(() => {
      if (petState !== STATES.EVOLVING) {
        setPetState(STATES.IDLE);
        setStats(s => ({ ...s, [statKey]: Math.min(100, s[statKey] + boost) }));
        setXp(x => x + 35); 
        addLog(logText);
      }
    }, 2000);
  };

  // ---------------------------------------------------------
  // RENDER HELPERS
  // ---------------------------------------------------------
  
  const stage = {
    isEgg: level < 2,
    hasFeet: level >= 4,
    hasCrest: level >= 7,
    hasHands: level >= 12,
    isSage: level >= 20,
    isCosmic: level >= 48
  };

  const hygieneLow = stats.hygiene < 30;
  const isEvolving = petState === STATES.EVOLVING;
  const isCraving = petState === STATES.CRAVING;

  // --- AAA SECONDARY MOTION MATH ---
  const breatheSpeed = stage.isSage ? 0.3 : stage.isEgg ? 1.5 : 0.6; 
  const breatheCycle = frame * breatheSpeed;
  
  let yOffset = Math.sin(breatheCycle) * 2;
  let scaleX = 1 + Math.cos(breatheCycle) * 0.02;
  let scaleY = 1 - Math.sin(breatheCycle) * 0.03;

  if (isCraving) {
    yOffset = (Math.random() * 2 - 1) * 2; 
    scaleX = 1; scaleY = 1;
  }
  if (petState === STATES.EXCITED) {
    yOffset = -Math.abs(Math.sin(frame * 1.5)) * 12; 
    scaleY = 1 + (yOffset / 20); 
    scaleX = 1 - (yOffset / 30); 
  }

  const hairYOffset = Math.sin((frame - 2) * breatheSpeed) * 3;
  const eyeOffsetX = (focusTarget - 2); 

  const mouthAnchor = { x: 32, y: 44 + yOffset * scaleY };
  const rightHandAnchor = { x: 50, y: 36 + yOffset * scaleY };

  return (
    <div className={`h-screen w-full bg-[#0a0a0c] text-white flex flex-col overflow-hidden font-mono select-none ${isEvolving ? 'animate-pulse' : ''}`}>
      
      {/* 16-BIT UI HEADER */}
      <header className="h-16 border-b-4 border-indigo-900 bg-[#161626] flex items-center justify-between px-6 shrink-0 z-50">
        <div className="flex items-center gap-4">
          <div className="w-10 h-10 bg-indigo-600 border-2 border-white flex items-center justify-center shadow-[4px_4px_0_#000]">
            <Dna className="w-6 h-6 animate-pulse text-indigo-100" />
          </div>
          <div>
            <h1 className="text-xl font-black tracking-tighter text-indigo-300">BYTELING_OS.v2</h1>
            <div className="flex gap-4 text-[10px] font-bold text-indigo-500 mt-1">
              <span>LVL: {level < 10 ? `0${level}` : level}</span>
              <span>XP: {xp}/{level * 100}</span>
              <span>STAGE: {
                stage.isCosmic ? 'COSMIC' : 
                stage.isSage ? 'SAGE' : 
                stage.hasHands ? 'COMPANION' : 
                stage.hasCrest ? 'LEARNER' : 
                stage.hasFeet ? 'TODDLER' : 
                stage.isEgg ? 'EGG' : 'INFANT'
              }</span>
            </div>
          </div>
        </div>

        <div className={`h-8 px-4 flex items-center border-2 ${isCraving ? 'bg-red-950 border-red-500 text-red-500' : 'bg-black border-indigo-500 text-emerald-400'}`}>
           <span className="text-[10px] uppercase font-bold animate-pulse">
             {isCraving ? '!! CRITICAL NEEDS !!' : isEvolving ? '>> METAMORPHOSIS <<' : '● SIMULATION_ACTIVE'}
           </span>
        </div>
      </header>

      {/* GAME STAGE */}
      <main className="flex-1 relative flex overflow-hidden">
        
        {/* Retro Grid Background */}
        <div className="absolute inset-0 z-0 pointer-events-none" 
             style={{ 
               backgroundImage: 'linear-gradient(#222 1px, transparent 1px), linear-gradient(90deg, #222 1px, transparent 1px)', 
               backgroundSize: '32px 32px',
               opacity: isEvolving ? 0.8 : 0.3,
               transform: isEvolving ? `translate(${(Math.random() - 0.5) * 10}px, ${(Math.random() - 0.5) * 10}px)` : 'none'
             }} />

        {/* HUD: Left Panel (Stats) */}
        <div className="w-64 p-6 z-20 flex flex-col gap-6 border-r-4 border-indigo-900/50 bg-black/40 backdrop-blur-sm">
          <StatBar icon={<Coffee />} label="HUNGER" value={stats.hunger} color="bg-orange-500" />
          <StatBar icon={<Zap />} label="ENERGY" value={stats.energy} color="bg-yellow-400" />
          <StatBar icon={<Heart />} label="FUN" value={stats.fun} color="bg-pink-500" />
          <StatBar icon={<Droplets />} label="HYGIENE" value={stats.hygiene} color="bg-cyan-400" />
          
          {/* ADMIN TOOLS */}
          <div className="mt-2 border-t-2 border-indigo-900/50 pt-4">
            <h3 className="text-[10px] text-red-500 mb-2 font-bold animate-pulse">ADMIN_TOOLS</h3>
            <button 
              onClick={adminCycleStage}
              disabled={isEvolving}
              className="w-full py-2 mb-2 bg-red-950/50 border-2 border-red-900 text-[8px] text-red-400 hover:bg-red-900 hover:text-white transition-colors disabled:opacity-50 pixel-border"
            >
              FORCE_EVOLVE()
            </button>
            <button 
              onClick={adminCycleCostume}
              disabled={isEvolving}
              className="w-full py-2 bg-indigo-950/50 border-2 border-indigo-900 text-[8px] text-indigo-400 hover:bg-indigo-900 hover:text-white transition-colors disabled:opacity-50 pixel-border"
            >
              CYCLE_COSTUME()
            </button>
          </div>

          <div className="mt-auto">
            <h3 className="text-[10px] text-indigo-500 mb-2">SYSTEM_LOGS</h3>
            <div className="space-y-2">
              {logs.map(log => (
                <div key={log.id} className="text-[9px] border-l-2 border-indigo-600 pl-2 text-indigo-300">
                  <span className="opacity-50">[{log.time}]</span> {log.text}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* THE VIEWPORT (Creature Renderer) */}
        <div className="flex-1 relative flex items-center justify-center">
            
            {/* Status Overlay Float */}
            {petState !== STATES.IDLE && petState !== STATES.EVOLVING && (
              <div className="absolute top-20 text-4xl font-black italic tracking-tighter text-white/20 uppercase z-0 pointer-events-none">
                {petState}...
              </div>
            )}

            {/* CREATURE WRAPPER (Flash transition managed here) */}
            <div className={`relative w-96 h-96 transition-transform duration-200 ease-in-out ${isEvolving ? 'scale-125' : 'scale-100'} ${isFlashing ? 'animate-flash' : ''}`}
                 style={{ 
                   imageRendering: 'pixelated',
                   filter: isEvolving ? 'brightness(2) contrast(1.5) drop-shadow(0 0 20px white)' : 'none'
                 }}>
              
              {/* Floor Shadow */}
              <div className="absolute bottom-12 left-1/2 -translate-x-1/2 w-48 h-8 bg-black/40 rounded-[100%] blur-md transition-all duration-100" 
                   style={{ transform: `scale(${1 - (yOffset * 0.05)})`, opacity: petState === STATES.EXCITED ? 0.2 : 0.8 }} />

              {/* PIXEL SVG CANVAS */}
              <svg viewBox="0 0 64 64" className="w-full h-full drop-shadow-[0_15px_15px_rgba(0,0,0,0.5)] overflow-visible" shapeRendering="crispEdges">
                
                {/* DYNAMIC TRAIT: Cosmic Aura (Lvl 48+) */}
                {stage.isCosmic && (
                  <g className="animate-[spin_10s_linear_infinite]" style={{ transformOrigin: '32px 32px' }}>
                    <ellipse cx="32" cy="32" rx="28" ry="12" fill="none" stroke="#06b6d4" strokeWidth="1" strokeDasharray="4 4" />
                    <ellipse cx="32" cy="32" rx="12" ry="28" fill="none" stroke="#818cf8" strokeWidth="1" strokeDasharray="4 4" />
                  </g>
                )}

                {/* SQUASH & STRETCH GROUP (Applies to entire body unit) */}
                <g style={{ 
                     transform: `translate(32px, 56px) scale(${scaleX}, ${scaleY}) translate(-32px, -56px) translateY(${yOffset}px)`
                   }}>
                  
                  {/* --- STAGE: EGG --- */}
                  {stage.isEgg && (
                    <g className={petState !== STATES.SLEEPY ? 'animate-pulse' : ''}>
                      <ellipse cx="32" cy="40" rx="14" ry="16" fill="#F8FAFC" />
                      <rect x="24" y="30" width="4" height="4" fill="#E2E8F0" />
                      <rect x="36" y="44" width="6" height="4" fill="#E2E8F0" />
                      <rect x="28" y="48" width="4" height="2" fill="#E2E8F0" />
                    </g>
                  )}

                  {/* --- STAGE: POST-EGG (Infant -> Cosmic) --- */}
                  {!stage.isEgg && (
                    <>
                      {/* COSTUME: NINJA SWORD (Background Layer) */}
                      {costume === 'ninja' && (
                        <g>
                          <rect x="12" y="16" width="4" height="24" transform="rotate(-30 14 28)" fill="#cbd5e1" />
                          <rect x="10" y="36" width="8" height="4" transform="rotate(-30 14 28)" fill="#334155" />
                        </g>
                      )}

                      {/* SECONDARY MOTION: Crest/Hair */}
                      {stage.hasCrest && (
                        <g style={{ transform: `translateY(${hairYOffset}px)` }}>
                          <rect x="28" y="16" width="8" height="10" fill={stage.isCosmic ? "#06b6d4" : "#FBBF24"} />
                          <rect x="30" y="12" width="4" height="4" fill={stage.isCosmic ? "#22d3ee" : "#F59E0B"} />
                          <rect x="31" y="13" width="2" height="2" fill="#FEF3C7" />
                        </g>
                      )}

                      {/* COSTUME: WIZARD HAT (Attached to hair physics) */}
                      {costume === 'wizard' && (
                        <g style={{ transform: `translateY(${hairYOffset - 4}px)` }}>
                          <polygon points="32,2 18,20 46,20" fill="#7e22ce" />
                          <rect x="10" y="20" width="44" height="4" rx="2" fill="#6b21a8" />
                          <rect x="30" y="12" width="4" height="4" fill="#facc15" />
                        </g>
                      )}

                      {/* FEET */}
                      {stage.hasFeet && (
                        <g>
                          <rect x="20" y="48" width="8" height="4" fill="#4F46E5" />
                          <rect x="36" y="48" width="8" height="4" fill="#4F46E5" />
                        </g>
                      )}

                      {/* MAIN BODY BLOB */}
                      <rect x="18" y="24" width="28" height="26" rx="4" fill={stage.isCosmic ? "#312e81" : "#6366F1"} />
                      <rect x="20" y="22" width="24" height="30" rx="4" fill={stage.isCosmic ? "#312e81" : "#6366F1"} />
                      
                      {/* Shading */}
                      <rect x="20" y="24" width="20" height="4" fill={stage.isCosmic ? "#4338ca" : "#818CF8"} />
                      <rect x="18" y="28" width="4" height="16" fill={stage.isCosmic ? "#1e1b4b" : "#4F46E5"} />

                      {/* DYNAMIC TRAIT: Sage Wisdom Lines */}
                      {stage.isSage && (
                        <>
                          <rect x="26" y="26" width="12" height="1" fill="#4F46E5" opacity="0.6" />
                          <rect x="28" y="28" width="8" height="1" fill="#4F46E5" opacity="0.6" />
                        </>
                      )}

                      {/* COSTUME: ASTRONAUT CHEST PANEL */}
                      {costume === 'astronaut' && (
                        <g>
                          <rect x="26" y="42" width="12" height="8" rx="1" fill="#f1f5f9" />
                          <rect x="28" y="44" width="2" height="2" fill="#ef4444" />
                          <rect x="32" y="44" width="4" height="2" fill="#3b82f6" />
                        </g>
                      )}

                      {/* DYNAMIC TRAIT: Hygiene Filth Layer */}
                      {hygieneLow && (
                        <g opacity="0.7">
                          <rect x="22" y="30" width="2" height="2" fill="#78350f" />
                          <rect x="38" y="40" width="4" height="2" fill="#78350f" />
                          <rect x="26" y="46" width="2" height="2" fill="#78350f" />
                          <rect x="40" y="26" width="2" height="2" fill="#78350f" />
                        </g>
                      )}

                      {/* FACE GROUP (Animated) */}
                      <g style={{ transform: `translateY(${petState === STATES.BORED ? 2 : 0}px)` }}>
                        
                        {/* COSTUME: NINJA HEADBAND */}
                        {costume === 'ninja' && (
                          <g>
                            <rect x="16" y="26" width="32" height="4" fill="#dc2626" />
                            {/* Tails blowing in wind */}
                            <rect x="10" y={26 + Math.sin(frame) * 1} width="6" height="2" fill="#b91c1c" />
                            <rect x="8" y={28 + Math.cos(frame) * 1} width="4" height="2" fill="#b91c1c" />
                          </g>
                        )}

                        {/* EYES (With Tracking) */}
                        {petState === STATES.SLEEPY ? (
                          <>
                            <rect x="23" y="34" width="6" height="2" fill="#1e1b4b" />
                            <rect x="35" y="34" width="6" height="2" fill="#1e1b4b" />
                            {frame % 20 < 10 && <text x="45" y="25" fontSize="6" fill="#818cf8" fontFamily="sans-serif">z</text>}
                            {frame % 20 >= 10 && <text x="50" y="18" fontSize="8" fill="#818cf8" fontFamily="sans-serif">Z</text>}
                          </>
                        ) : (
                          <>
                            <rect x="22" y="32" width="8" height="6" fill="white" />
                            <rect x="34" y="32" width="8" height="6" fill="white" />
                            <g style={{ transform: `translate(${eyeOffsetX}px, ${petState === STATES.EXCITED ? -1 : 0}px)` }}>
                              <rect x="25" y="34" width="3" height="3" fill="#000" />
                              <rect x="37" y="34" width="3" height="3" fill="#000" />
                              <rect x="25" y="34" width="1" height="1" fill="white" />
                              <rect x="37" y="34" width="1" height="1" fill="white" />
                            </g>
                          </>
                        )}

                        {/* CHEEK SPOTS */}
                        {!stage.isEgg && (
                          <g opacity={petState === STATES.HAPPY ? "0.8" : "0.3"}>
                            <rect x="20" y="38" width="3" height="2" fill="#ef4444" />
                            <rect x="41" y="38" width="3" height="2" fill="#ef4444" />
                          </g>
                        )}

                        {/* MOUTH */}
                        {petState === STATES.HAPPY || petState === STATES.EXCITED ? (
                          <rect x="30" y="42" width="4" height="4" fill="#000" />
                        ) : petState === STATES.BORED ? (
                          <rect x="30" y="44" width="4" height="1" fill="#1e1b4b" />
                        ) : isCraving ? (
                          <rect x="28" y="44" width="8" height="2" fill="#000" />
                        ) : (
                          <rect x="31" y="43" width="2" height="1" fill="#1e1b4b" />
                        )}

                        {/* COSTUME: ASTRONAUT HELMET DOME */}
                        {costume === 'astronaut' && (
                          <g>
                            <rect x="12" y="14" width="40" height="38" rx="16" fill="#7dd3fc" opacity="0.4" />
                            <rect x="16" y="18" width="10" height="6" rx="3" fill="#ffffff" opacity="0.6" />
                          </g>
                        )}
                      </g>

                      {/* HANDS (Lvl 12+) - Rendered last to overlap */}
                      {stage.hasHands && (
                        <g>
                          <rect x="12" y={34 + (petState === STATES.EXCITED ? -8 : 0)} width="6" height="6" rx="1" fill={stage.isCosmic ? "#6366f1" : (costume === 'astronaut' ? "#f1f5f9" : "#818CF8")} />
                          <rect x="46" y={34 + (petState === STATES.EXCITED ? -8 : 0)} width="6" height="6" rx="1" fill={stage.isCosmic ? "#6366f1" : (costume === 'astronaut' ? "#f1f5f9" : "#818CF8")} />
                        </g>
                      )}
                    </>
                  )}
                </g>

                {/* --- ANCHOR PROPS --- */}
                {petState === STATES.EATING && (
                  <g style={{ transform: `translate(${mouthAnchor.x - 4}px, ${mouthAnchor.y - 4}px)` }}>
                    <rect x="0" y="0" width="8" height="8" fill="#f59e0b" />
                    <rect x="2" y="2" width="4" height="4" fill="#b45309" />
                  </g>
                )}
                
                {petState === STATES.EXCITED && stage.hasHands && (
                  <g style={{ transform: `translate(${rightHandAnchor.x - 4}px, ${rightHandAnchor.y - 12}px)` }}>
                    <rect x="2" y="0" width="4" height="10" fill="#cbd5e1" />
                    <rect x="0" y="0" width="8" height="3" fill="#334155" />
                    <rect x="0" y="7" width="8" height="3" fill="#334155" />
                  </g>
                )}

                {/* COSTUME PROP: WIZARD WAND IN HAND */}
                {costume === 'wizard' && stage.hasHands && (
                  <g style={{ transform: `translate(${rightHandAnchor.x}px, ${rightHandAnchor.y - 20}px)` }}>
                    <rect x="0" y="0" width="2" height="16" fill="#854d0e" />
                    <rect x="-1" y="-2" width="4" height="4" fill="#facc15" className="animate-pulse" />
                  </g>
                )}
                
                {petState === STATES.CLEANING && (
                  <g style={{ transform: `translate(28px, ${30 + yOffset}px)` }}>
                     <circle cx="0" cy="0" r="4" fill="#bae6fd" opacity="0.6" />
                     <circle cx="8" cy="4" r="3" fill="#bae6fd" opacity="0.6" />
                     <circle cx="4" cy="8" r="5" fill="#bae6fd" opacity="0.6" />
                  </g>
                )}

              </svg>
            </div>
            
        </div>
      </main>

      {/* AAA BUTTON DOCK */}
      <footer className="h-28 bg-[#161626] border-t-4 border-indigo-900 z-50 flex items-center justify-center gap-4 px-6 shrink-0 shadow-[0_-4px_0_#000]">
         <ActionButton 
           idx={0} icon={<Coffee />} label="FEED" color="orange" hotkey="1"
           disabled={isEvolving || petState !== STATES.IDLE}
           onClick={() => interact(STATES.EATING, 'hunger', 40, 0, "FED: PIXEL NUTRIENT")} />
           
         <ActionButton 
           idx={1} icon={<Droplets />} label="WASH" color="cyan" hotkey="2"
           disabled={isEvolving || petState !== STATES.IDLE}
           onClick={() => interact(STATES.CLEANING, 'hygiene', 50, 1, "WASHED: BUBBLE SCRUB")} />
           
         <ActionButton 
           idx={2} icon={<Heart />} label="PET" color="pink" hotkey="3"
           disabled={isEvolving || petState !== STATES.IDLE}
           onClick={() => interact(STATES.HAPPY, 'fun', 30, 2, "PET: ADMIN AFFECTION")} />
           
         <ActionButton 
           idx={3} icon={<Activity />} label="TRAIN" color="yellow" hotkey="4"
           disabled={isEvolving || petState !== STATES.IDLE}
           onClick={() => interact(STATES.EXCITED, 'energy', -20, 3, "TRAIN: +XP BURST")} />
           
         <ActionButton 
           idx={4} icon={<Moon />} label="REST" color="slate" hotkey="5"
           disabled={isEvolving || petState !== STATES.IDLE}
           onClick={() => interact(STATES.SLEEPY, 'energy', 60, 4, "REST: POWER DOWN")} />
      </footer>

      {/* GLOBAL STYLES & FONTS */}
      <style dangerouslySetInnerHTML={{ __html: `
        @import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');
        h1, h2, h3, span, button, text, div {
          font-family: 'Press Start 2P', cursive, monospace;
        }
        
        /* Pixel Button Borders */
        .pixel-border {
          box-shadow: 
            inset -4px -4px 0px rgba(0,0,0,0.3),
            inset 4px 4px 0px rgba(255,255,255,0.2),
            4px 4px 0px #000;
        }
        .pixel-border:active:not(:disabled) {
          box-shadow: 
            inset 4px 4px 0px rgba(0,0,0,0.3),
            0px 0px 0px #000 !important;
          transform: translate(4px, 4px);
        }

        /* Flash Animation */
        @keyframes flashbang {
          0% { filter: brightness(1); }
          15% { filter: brightness(10) contrast(3) drop-shadow(0 0 100px white); }
          100% { filter: brightness(1); }
        }
        .animate-flash {
          animation: flashbang 0.4s ease-out forwards;
        }
      `}} />
    </div>
  );
}

// --- PIXEL UI COMPONENTS ---

function StatBar({ icon, label, value, color }) {
  const chunks = Math.round(value / 10);
  
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between text-[10px] text-white">
        <div className="flex items-center gap-2">
          {React.cloneElement(icon, { size: 12, className: "text-indigo-400" })}
          <span>{label}</span>
        </div>
        <span className={value < 30 ? 'text-red-400 animate-pulse' : 'text-indigo-300'}>{value}%</span>
      </div>
      <div className="h-4 bg-black border-2 border-indigo-900 p-0.5 flex gap-0.5">
        {[...Array(10)].map((_, i) => (
          <div key={i} className={`h-full flex-1 ${i < chunks ? color : 'bg-transparent'}`} />
        ))}
      </div>
    </div>
  );
}

function ActionButton({ icon, label, color, onClick, disabled, hotkey }) {
  const colors = {
    orange: 'bg-orange-600 border-orange-800 hover:bg-orange-500',
    cyan: 'bg-cyan-600 border-cyan-800 hover:bg-cyan-500',
    pink: 'bg-pink-600 border-pink-800 hover:bg-pink-500',
    yellow: 'bg-yellow-600 border-yellow-800 hover:bg-yellow-500',
    slate: 'bg-slate-600 border-slate-800 hover:bg-slate-500',
  };

  return (
    <button 
      onClick={onClick}
      disabled={disabled}
      className={`relative flex flex-col items-center justify-center w-20 h-20 border-4 transition-all pixel-border ${colors[color]} ${disabled ? 'opacity-50 grayscale cursor-not-allowed' : ''}`}
    >
      <div className="text-white mb-2">
        {React.cloneElement(icon, { size: 24, strokeWidth: 3 })}
      </div>
      <span className="text-[8px] font-black text-white">{label}</span>
      
      <div className="absolute -top-3 -right-3 w-6 h-6 bg-black border-2 border-white text-white text-[8px] flex items-center justify-center pointer-events-none">
        {hotkey}
      </div>
    </button>
  );
}
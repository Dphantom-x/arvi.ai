import { useState } from 'react'
import VoiceCompanion from './VoiceCompanion'

interface ShowCard {
  id: string;
  title: string;
  img: string;
  badge?: string;
}

const ACTIVE_SHOWS: ShowCard[] = [
  { id: 'stranger-things', title: 'Stranger Things', img: '/thumnail/thumnail-stranger-things.jpg', badge: 'Top 10' },
  { id: 'rick-and-morty', title: 'Rick and Morty', img: '/thumnail/thumnail-rick-and-morty.jpg', badge: 'New Episodes' },
  { id: 'supernatural', title: 'Supernatural', img: '/thumnail/thumnail-supernatueral.jpg', badge: 'Fan Favorite' },
]

const FILLER_SHOWS: ShowCard[] = [
  { id: 'better-call-saul', title: 'Better Call Saul', img: '/thumnail/thumnail-extra1.jpg' },
  { id: 'brooklyn-99', title: 'Brooklyn Nine-Nine', img: '/thumnail/thumnail-extra4.jpg' },
  { id: 'young-sheldon', title: 'Young Sheldon', img: '/thumnail/thumnail-extra5.jpg' },
  { id: 'breaking-bad', title: 'Breaking Bad', img: '/thumnail/thumnail-extra3.jpg' },
]

export default function App() {
  const [activeShow, setActiveShow] = useState<string | null>(null)
  const [isAgentActive, setIsAgentActive] = useState(false)

  // ─── Full-screen video mode ───
  if (activeShow) {
    return (
      <div className="fixed inset-0 bg-black z-50 overflow-hidden">
        <VoiceCompanion showId={activeShow} onBack={() => setActiveShow(null)} isAgentActive={isAgentActive} setIsAgentActive={setIsAgentActive} />
      </div>
    )
  }

  // ─── Browse mode ───
  return (
    <div className="min-h-screen bg-[#141414] text-white">
      {/* ─── Navbar ─── */}
      <nav className="fixed top-0 z-50 w-full bg-gradient-to-b from-black/80 to-transparent px-8 py-4 flex items-center gap-8">
        <span className="text-red-600 text-3xl font-extrabold tracking-wider select-none">
          NestFlicks
        </span>
        <div className="hidden md:flex gap-5 text-sm text-gray-300">
          <a href="#" className="hover:text-white transition">Home</a>
          <a href="#" className="hover:text-white transition">Shows</a>
          <a href="#" className="hover:text-white transition">Movies</a>
          <a href="#" className="hover:text-white transition">New & Popular</a>
          <a href="#" className="hover:text-white transition">My List</a>
        </div>
        <div className="ml-auto flex items-center gap-4 text-sm text-gray-300">
          <button className="hover:text-white transition">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" /></svg>
          </button>
          <span className="hover:text-white transition cursor-pointer">Kids</span>
          <button onClick={() => setIsAgentActive(prev => !prev)} className="relative">
            <img
              src="/thumnail/profile.jpg"
              alt="Agent"
              className={`w-8 h-8 rounded-full object-cover transition-all duration-300 ${
                isAgentActive
                  ? 'ring-2 ring-red-600 shadow-[0_0_15px_rgba(220,38,38,0.7)]'
                  : 'ring-1 ring-white/30 opacity-60 hover:opacity-100'
              }`}
            />
            {isAgentActive && (
              <span className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-red-500 rounded-full border-2 border-black animate-pulse" />
            )}
          </button>
        </div>
      </nav>

      {/* ─── Hero Section ─── */}
      <section className="relative w-full aspect-[16/7] min-h-[480px] max-h-[85vh]">
        <img
          src="/thumnail/hero-with-overlay.png"
          alt="Featured"
          className="w-full h-full object-cover object-top"
        />
        {/* Bottom fade */}
        <div className="absolute inset-x-0 bottom-0 h-32 bg-gradient-to-t from-[#141414] to-transparent" />
      </section>

      {/* ─── Thumbnail Rows ─── */}
      <div className="-mt-16 relative z-10 px-8 pb-12">
        {/* Your Next Watch */}
        <h2 className="text-2xl font-semibold mb-4 mt-8">Your Next Watch</h2>
        <div className="flex gap-3 overflow-x-auto scrollbar-hide pb-4">
          {[...ACTIVE_SHOWS, ...FILLER_SHOWS].map((show) => (
            <div
              key={show.id}
              onClick={() => setActiveShow(show.id)}
              className="group relative flex-shrink-0 cursor-pointer rounded-md overflow-hidden transition-transform duration-200 hover:scale-105 hover:z-10"
              style={{ width: 'calc((100vw - 82px) / 7)' }}
            >
              <img
                src={show.img}
                alt={show.title}
                className="w-full aspect-video object-cover"
              />
              {show.badge && (
                <span className="absolute bottom-2 left-2 bg-red-600 text-white text-xs font-bold px-2 py-0.5 rounded">
                  {show.badge}
                </span>
              )}
            </div>
          ))}
        </div>

        {/* Trending Now */}
        <h2 className="text-2xl font-semibold mb-4 mt-8">Trending Now</h2>
        <div className="flex gap-3 overflow-x-auto scrollbar-hide pb-4">
          {[...FILLER_SHOWS, ...ACTIVE_SHOWS].map((show) => (
            <div
              key={show.id + '-trending'}
              onClick={() => setActiveShow(show.id)}
              className="group relative flex-shrink-0 cursor-pointer rounded-md overflow-hidden transition-transform duration-200 hover:scale-105 hover:z-10"
              style={{ width: 'calc((100vw - 82px) / 7)' }}
            >
              <img
                src={show.img}
                alt={show.title}
                className="w-full aspect-video object-cover"
              />
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

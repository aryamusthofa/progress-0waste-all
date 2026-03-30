import React from 'react'
import { useTranslation } from 'react-i18next'
import { useAuth } from '../context/AuthContext'

const HomeIcon = ({ filled }) => (
  <svg width="22" height="22" fill={filled ? 'currentColor' : 'none'} viewBox="0 0 24 24" stroke="currentColor" strokeWidth={filled ? 0 : 2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
  </svg>
)
const BagIcon = ({ filled }) => (
  <svg width="22" height="22" fill={filled ? 'currentColor' : 'none'} viewBox="0 0 24 24" stroke="currentColor" strokeWidth={filled ? 0 : 2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
  </svg>
)
const HeartIcon = ({ filled }) => (
  <svg width="22" height="22" fill={filled ? 'currentColor' : 'none'} viewBox="0 0 24 24" stroke="currentColor" strokeWidth={filled ? 0 : 2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
  </svg>
)
const ChatIcon = ({ filled }) => (
  <svg width="22" height="22" fill={filled ? 'currentColor' : 'none'} viewBox="0 0 24 24" stroke="currentColor" strokeWidth={filled ? 0 : 2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
  </svg>
)
const UserIcon = ({ filled }) => (
  <svg width="22" height="22" fill={filled ? 'currentColor' : 'none'} viewBox="0 0 24 24" stroke="currentColor" strokeWidth={filled ? 0 : 2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
  </svg>
)
const ShopIcon = ({ filled }) => (
  <svg width="22" height="22" fill={filled ? 'currentColor' : 'none'} viewBox="0 0 24 24" stroke="currentColor" strokeWidth={filled ? 0 : 2}>
    <path strokeLinecap="round" strokeLinejoin="round" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
  </svg>
)

export default function BottomNav({ active, navigate }) {
  const { profile } = useAuth()
  const { t } = useTranslation()
  const isPartner = profile?.role === 'partner' && profile?.is_verified

  const items = [
    { key: 'home',    label: 'Beranda',  icon: (f) => <HomeIcon filled={f} /> },
    { key: 'orders',  label: t('orders'), icon: (f) => <BagIcon filled={f} /> },
    { key: 'wishlist',label: 'Wishlist', icon: (f) => <HeartIcon filled={f} /> },
    { key: 'chat',    label: 'Eco AI',   icon: (f) => <ChatIcon filled={f} /> },
    ...(isPartner ? [{ key: 'partner', label: 'Mitra', icon: (f) => <ShopIcon filled={f} /> }] : []),
    { key: 'profile', label: t('profile'), icon: (f) => <UserIcon filled={f} /> },
  ]

  return (
    <nav
      className="fixed bottom-4 left-1/2 -translate-x-1/2 w-[calc(100%-32px)] max-w-[398px] z-50"
      style={{
        background: 'rgba(255,255,255,0.96)',
        backdropFilter: 'blur(16px)',
        WebkitBackdropFilter: 'blur(16px)',
        borderRadius: '24px',
        boxShadow: '0 8px 32px rgba(0,0,0,0.12), 0 2px 8px rgba(0,0,0,0.06)',
        padding: '8px 4px',
        border: '1px solid rgba(255,255,255,0.8)',
      }}
    >
      <div className="flex items-center justify-around">
        {items.map(item => {
          const isActive = active === item.key
          return (
            <button
              key={item.key}
              onClick={() => navigate(item.key)}
              className="flex flex-col items-center gap-0.5 px-2 py-1.5 rounded-2xl transition-all duration-200 min-w-[44px]"
              style={{
                color: isActive ? '#3ec976' : '#9ca3af',
                background: isActive ? 'rgba(62,201,118,0.1)' : 'transparent',
              }}
            >
              {item.icon(isActive)}
              <span className="text-[10px] font-semibold">{item.label}</span>
            </button>
          )
        })}
      </div>
    </nav>
  )
}

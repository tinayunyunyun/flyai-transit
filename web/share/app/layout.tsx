import type { Metadata } from 'next'
import './globals.css'
import '../styles/tokens.css'

export const metadata: Metadata = {
  title: 'FlyAI Transit — 转机助手',
  description: '智能转机指引，让每次转机都从容不迫',
  openGraph: {
    title: 'FlyAI Transit — 转机助手',
    description: '智能转机指引，让每次转机都从容不迫',
    type: 'website',
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow+Semi+Condensed:wght@400;500;600;700;800;900&family=Roboto+Mono:wght@400;500;600&family=Noto+Sans+SC:wght@400;500;600;700;900&display=swap"
          rel="stylesheet"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </head>
      <body>
        {children}
      </body>
    </html>
  )
}

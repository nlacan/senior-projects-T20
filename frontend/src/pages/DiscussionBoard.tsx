/**
 * DiscussionBoard.tsx shows a mocked discussion feed: static posts from a
 * few fake users, each tagged with program + topic hashtags, plus a
 * compose box that adds a new post to the top under the current user's
 * name. Not persisted, resets on refresh, purely a demo of the interaction.
 */

import { useState } from 'react'
import { Link } from 'react-router'
import './DiscussionBoard.css'

interface Post {
    id: string
    author: string
    text: string
    tags: string[]
}

const TAG_COLORS: Record<string, string> = {
    Barcelona: '#e07a9e',
    Tokyo: '#5cb8d1',
    Finances: '#f5a623',
    Visa: '#9b7fd4',
    Packing: '#6fbf73',
    Tips: '#4a90d9',
    General: '#9aa5ad',
}
const FALLBACK_TAG_COLORS = ['#3d6d87', '#f5d976', '#7fb8d9', '#c3799c', '#6fbf73']

function getTagColor(tag: string, index: number): string {
    return TAG_COLORS[tag] ?? FALLBACK_TAG_COLORS[index % FALLBACK_TAG_COLORS.length]
}

const initialPosts: Post[] = [
    { id: 'p1', author: 'Hachiware', text: "does anyone know if the housing deposit is refundable if plans change?? trying to budget carefully lol", tags: ['Barcelona', 'Finances'] },
    { id: 'p2', author: 'Usagi', text: "HELPPP i packed way too many snacks for my trip last year. bring an extra bag just in case!!", tags: ['Tokyo', 'Packing'] },
    { id: 'p3', author: 'Chiikawa', text: "erai... i finally finished my visa paperwork. it took so long but i did it", tags: ['Barcelona', 'Visa'] },
    { id: 'p4', author: 'Usagi', text: "does the scholarship money come before or after tuition is due?? someone pls explain", tags: ['Tokyo', 'Finances'] },
    { id: 'p5', author: 'Hachiware', text: "pro tip: screenshot every confirmation email. the portal glitched on me twice", tags: ['Barcelona', 'Tips'] },
    { id: 'p6', author: 'Chiikawa', text: "so nervous but also excited... is it normal to feel both at once", tags: ['Tokyo', 'General'] },
]

function getFirstName(): string {
    const saved = localStorage.getItem('profile')
    if (!saved) return 'You'
    try {
        const profile = JSON.parse(saved)
        return profile.firstName || 'You'
    } catch {
        return 'You'
    }
}

export default function DiscussionBoard() {
    const [posts, setPosts] = useState<Post[]>(initialPosts)
    const [draft, setDraft] = useState<string>('')

    function handlePost() {
        if (!draft.trim()) return
        const newPost: Post = {
            id: `p${Date.now()}`,
            author: getFirstName(),
            text: draft.trim(),
            tags: ['General'],
        }
        setPosts([newPost, ...posts])
        setDraft('')
    }

    return (
        <div className="discussion-page">
            <h2 className="page-title">Discussion Board</h2>

            <div className="section-box compose-box">
                <div className="section-header-bar">+ Post</div>
                <div className="compose-row">
                    <input
                        type="text"
                        placeholder="Share something with other students..."
                        value={draft}
                        onChange={(e) => setDraft(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && handlePost()}
                    />
                    <button className="post-button" onClick={handlePost}>Post</button>
                </div>
            </div>

            <div className="section-box posts-box">
                <div className="section-header-bar">Recent Posts</div>
                <div className="posts-list">
                    {posts.map((post) => (
                        <div className="post-card" key={post.id}>
                            <div className="post-author">{post.author}</div>
                            <div className="post-tags">
                                {post.tags.map((tag, index) => (
                                    <span
                                        key={tag}
                                        className="post-tag"
                                        style={{ backgroundColor: getTagColor(tag, index) }}
                                    >
                                        #{tag}
                                    </span>
                                ))}
                            </div>
                            <p className="post-text">{post.text}</p>
                        </div>
                    ))}
                </div>
            </div>

            <Link to="/dashboard" className="back-button">← Dashboard</Link>
        </div>
    )
}
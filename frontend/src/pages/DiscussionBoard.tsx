/**
 * DiscussionBoard.tsx shows a mocked discussion feed: static posts from a
 * few fake users, plus a compose box that adds a new post to the top under
 * the current user's name. Not persisted and resets on refresh, purely a
 * demo of the interaction.
 */

import { useState } from 'react'
import { Link } from 'react-router'
import './DiscussionBoard.css'

interface Post {
    id: string
    author: string
    text: string
}

const initialPosts: Post[] = [
    { id: 'p1', author: 'Hachiware', text: "does anyone know if the housing deposit is refundable if plans change?? trying to budget carefully lol" },
    { id: 'p2', author: 'Usagi', text: "HELPPP i packed way too many snacks for my trip last year. bring an extra bag just in case!!" },
    { id: 'p3', author: 'Chiikawa', text: "erai... i finally finished my visa paperwork. it took so long but i did it" },
    { id: 'p4', author: 'Usagi', text: "does the scholarship money come before or after tuition is due?? someone pls explain" },
    { id: 'p5', author: 'Hachiware', text: "pro tip: screenshot every confirmation email. the portal glitched on me twice" },
    { id: 'p6', author: 'Chiikawa', text: "so nervous but also excited... is it normal to feel both at once" },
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
                            <p className="post-text">{post.text}</p>
                        </div>
                    ))}
                </div>
            </div>

            <Link to="/dashboard" className="back-button">← Dashboard</Link>
        </div>
    )
}
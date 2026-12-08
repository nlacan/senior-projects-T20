/**
 * DiscussionBoard.tsx shows a mocked discussion feed: static posts from a
 * few fake users, each tagged with program + topic hashtags, plus a
 * compose box that adds a new post to the top under the current user's
 * name. Not persisted, resets on refresh, purely a demo of the interaction.
 */

import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import {
    getDiscussionPosts,
    createDiscussionPost,
    togglePostUpvote,
    getPrograms,
    type DiscussionPostResponse,
    type BackendProgram,
} from '../api'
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
    const [posts, setPosts] = useState<DiscussionPostResponse[]>([])
    const [programs, setPrograms] = useState<BackendProgram[]>([])
    const [selectedProgramId, setSelectedProgramId] = useState<string>('')
    const [title, setTitle] = useState<string>('')
    const [draft, setDraft] = useState<string>('')
    const [loading, setLoading] = useState<boolean>(true)
    const [error, setError] = useState<string>('')

    useEffect(() => {
        async function loadBoardData() {
            try {
                const [postsData, programsData] = await Promise.all([
                    getDiscussionPosts(),
                    getPrograms(),
                ])
                setPosts(postsData)
                setPrograms(programsData)
                if (programsData.length > 0) {
                    setSelectedProgramId(String(programsData[0].id))
                }
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to load discussion board.')
            } finally {
                setLoading(false)
            }
        }
        loadBoardData()
    }, [])

    async function handlePost() {
        if (!title.trim() || !draft.trim() || !selectedProgramId) return
        setError('')

        try {
            const created = await createDiscussionPost({
                program: Number(selectedProgramId),
                title: title.trim(),
                body: draft.trim(),
            })
            setPosts([created, ...posts])
            setTitle('')
            setDraft('')
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to create post.')
        }
    }

    async function handleUpvote(postId: number) {
        try {
            const res = await togglePostUpvote(postId)
            setPosts(posts.map((p) =>
                p.id === postId
                    ? { ...p, has_upvoted: res.upvoted, upvote_count: res.upvote_count }
                    : p
            ))
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to toggle upvote.')
        }
    }

    function getProgramLabel(programId: number | null): string {
        if (!programId) return 'General'
        const match = programs.find((p) => p.id === programId)
        return match ? match.title : `Program #${programId}`
    }

    return (
        <div className="discussion-page">
            <h2 className="page-title">Discussion Board</h2>
            {error && <p className="auth-error">{error}</p>}

            <div className="section-box compose-box">
                <div className="section-header-bar">+ Post</div>
                <div className="compose-row" style={{ flexDirection: 'column' }}>
                    <select
                        value={selectedProgramId}
                        onChange={(e) => setSelectedProgramId(e.target.value)}
                    >
                        {programs.map((prog) => (
                            <option key={prog.id} value={prog.id}>
                                {prog.title}
                            </option>
                        ))}
                    </select>
                    <input
                        type="text"
                        placeholder="Post title..."
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                    />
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
            </div>

            <div className="section-box posts-box">
                <div className="section-header-bar">Recent Posts</div>
                {loading ? (
                    <p>Loading posts...</p>
                ) : posts.length === 0 ? (
                    <p>No posts yet. Start the conversation!</p>
                ) : (
                    <div className="posts-list">
                        {posts.map((post) => (
                            <div className="post-card" key={post.id}>
                                <div className="post-author">{post.author_email}</div>
                                <div className="post-tags">
                                    <span
                                        className="post-tag"
                                        style={{ backgroundColor: '#3d6d87' }}
                                    >
                                        #{getProgramLabel(post.program)}
                                    </span>
                                </div>
                                <strong>{post.title}</strong>
                                <p className="post-text">{post.body}</p>
                                <button
                                    type="button"
                                    className="post-button"
                                    style={{ marginTop: '0.5rem', padding: '0.3rem 0.8rem', fontSize: '0.8rem' }}
                                    onClick={() => handleUpvote(post.id)}
                                >
                                    {post.has_upvoted ? '▲ Upvoted' : '△ Upvote'} ({post.upvote_count})
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            <Link to="/dashboard" className="back-button">← Dashboard</Link>
        </div>
    )
}

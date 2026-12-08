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
    createDiscussionComment,
    getPrograms,
    type DiscussionPostResponse,
    type DiscussionCommentResponse,
    type BackendProgram,
} from '../api'
import './DiscussionBoard.css'

export default function DiscussionBoard() {
    const [posts, setPosts] = useState<DiscussionPostResponse[]>([])
    const [programs, setPrograms] = useState<BackendProgram[]>([])
    const [selectedProgramId, setSelectedProgramId] = useState<string>('')
    const [title, setTitle] = useState<string>('')
    const [draft, setDraft] = useState<string>('')
    const [commentDrafts, setCommentDrafts] = useState<Record<number, string>>({})
    const [replyingTo, setReplyingTo] = useState<{ postId: number; commentId: number; authorEmail: string } | null>(null)
    const [replyDraft, setReplyDraft] = useState<string>('')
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

    async function handleAddComment(postId: number) {
        const text = (commentDrafts[postId] || '').trim()
        if (!text) return
        setError('')

        try {
            const newComment = await createDiscussionComment(postId, text, null)
            setPosts(posts.map((p) =>
                p.id === postId
                    ? { ...p, comments: [...p.comments, newComment] }
                    : p
            ))
            setCommentDrafts({ ...commentDrafts, [postId]: '' })
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to post comment.')
        }
    }

    async function handleAddReply(postId: number, parentCommentId: number) {
        const text = replyDraft.trim()
        if (!text) return
        setError('')

        try {
            const newReply = await createDiscussionComment(postId, text, parentCommentId)
            setPosts(posts.map((p) => {
                if (p.id !== postId) return p
                return {
                    ...p,
                    comments: addReplyToTree(p.comments, parentCommentId, newReply),
                }
            }))
            setReplyDraft('')
            setReplyingTo(null)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to post reply.')
        }
    }

    function addReplyToTree(
        comments: DiscussionCommentResponse[],
        parentId: number,
        reply: DiscussionCommentResponse
        ): DiscussionCommentResponse[] {
            return comments.map((c) => {
                if (c.id === parentId) {
                    return { ...c, replies: [...(c.replies || []), reply] }
                }
                if (c.replies && c.replies.length > 0) {
                    return { ...c, replies: addReplyToTree(c.replies, parentId, reply) }
                }
                return c
            })
    }

    function getProgramLabel(programId: number | null): string {
        if (!programId) return 'General'
        const match = programs.find((p) => p.id === programId)
        return match ? match.title : `Program #${programId}`
    }

    function renderComment(postId: number, comment: DiscussionCommentResponse, depth = 0) {
        return (
            <div
                key={comment.id}
                className="comment-item"
                style={{ marginLeft: depth > 0 ? '1.25rem' : '0' }}
            >
                <div className="comment-header">
                    <span className="comment-author">{comment.author_email}</span>
                    <button
                        type="button"
                        className="reply-link"
                        onClick={() => {
                            setReplyingTo({ postId, commentId: comment.id, authorEmail: comment.author_email })
                            setReplyDraft('')
                        }}
                    >
                        Reply
                    </button>
                </div>
                <p className="comment-body">{comment.body}</p>

                {replyingTo?.postId === postId && replyingTo?.commentId === comment.id && (
                    <div className="compose-row reply-row">
                        <input
                            type="text"
                            placeholder={`Reply to ${comment.author_email}...`}
                            value={replyDraft}
                            onChange={(e) => setReplyDraft(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && handleAddReply(postId, comment.id)}
                        />
                        <button
                            type="button"
                            className="post-button"
                            onClick={() => handleAddReply(postId, comment.id)}
                        >
                            Reply
                        </button>
                        <button
                            type="button"
                            className="cancel-reply-button"
                            onClick={() => setReplyingTo(null)}
                        >
                            Cancel
                        </button>
                    </div>
                )}

                {comment.replies && comment.replies.map((reply) => renderComment(postId, reply, depth + 1))}
            </div>
        )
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

                                <div className="comments-section">
                                    {post.comments && post.comments.map((comment) => renderComment(post.id, comment))}

                                    <div className="compose-row comment-compose">
                                        <input
                                            type="text"
                                            placeholder="Write a comment..."
                                            value={commentDrafts[post.id] || ''}
                                            onChange={(e) =>
                                                setCommentDrafts({ ...commentDrafts, [post.id]: e.target.value })
                                            }
                                            onKeyDown={(e) => e.key === 'Enter' && handleAddComment(post.id)}
                                        />
                                        <button
                                            type="button"
                                            className="post-button"
                                            onClick={() => handleAddComment(post.id)}
                                        >
                                            Comment
                                        </button>
                                    </div>
                                </div>
                            </div>
                        ))}

                    </div>
                )}
            </div>

            <Link to="/dashboard" className="back-button">← Dashboard</Link>
        </div>
    )
}

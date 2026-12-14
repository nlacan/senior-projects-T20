import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import {
    getPrograms,
    getProfile,
    updateProfile,
    addWishlistProgram,
    removeWishlistProgram,
    type BackendProgram,
} from '../api'
import './ProgramsList.css'

interface ProgramCardProps {
    program: BackendProgram
    isWishlisted: boolean
    showSelectButton: boolean
    onToggleWishlist: () => void
    onSelect: () => void
}

function ProgramCard({ program, isWishlisted, showSelectButton, onToggleWishlist, onSelect }: ProgramCardProps) {
    const cost = program.tuition_cost ? Number(program.tuition_cost) : 0
    return (
        <div className="program-card">
            <div className="program-card-header">
                <div>
                    <h3>{program.title}</h3>
                    <p>{program.host_country} — {program.term}</p>
                    <p>Estimated cost: ${cost.toLocaleString()}</p>
                </div>
                <button className="wishlist-heart" onClick={onToggleWishlist}>
                    {isWishlisted ? '♥' : '♡'}
                </button>
            </div>
            {showSelectButton && (
                <button className="select-button" onClick={onSelect}>Select</button>
            )}
        </div>
    )
}

export default function ProgramsList() {
    const [programs, setPrograms] = useState<BackendProgram[]>([])
    const [wishlistIds, setWishlistIds] = useState<number[]>([])
    const [selectedId, setSelectedId] = useState<number | null>(null)
    const [loading, setLoading] = useState<boolean>(true)
    const [error, setError] = useState<string>('')

    const [showFilters, setShowFilters] = useState<boolean>(false)
    const [countryInput, setCountryInput] = useState<string>('')
    const [maxCostInput, setMaxCostInput] = useState<string>('')
    const [appliedCountry, setAppliedCountry] = useState<string>('')
    const [appliedMaxCost, setAppliedMaxCost] = useState<string>('')
    const [isSelecting, setIsSelecting] = useState<boolean>(false)

    useEffect(() => {
        async function loadData() {
            try {
                const [programsData, profileData] = await Promise.all([
                    getPrograms(),
                    getProfile().catch(() => null),
                ])
                setPrograms(programsData)
                if (profileData) {
                    setWishlistIds(profileData.wishlist_programs.map((p) => p.id))
                    setSelectedId(profileData.favorite_program ? profileData.favorite_program.id : null)
                }
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to load programs.')
            } finally {
                setLoading(false)
            }
        }
        loadData()
    }, [])

    async function toggleWishlist(id: number) {
        const isAlreadyWishlisted = wishlistIds.includes(id)
        try {
            const updatedProfile = isAlreadyWishlisted
                ? await removeWishlistProgram(id)
                : await addWishlistProgram(id)
            setWishlistIds(updatedProfile.wishlist_programs.map((p) => p.id))
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Could not update wishlist.')
        }
    }

    async function handleSelect(id: number) {
        try {
            const updatedProfile = await updateProfile({ favorite_program: id })
            setSelectedId(updatedProfile.favorite_program ? updatedProfile.favorite_program.id : id)
            setIsSelecting(false)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Could not select program.')
        }
    }

    const selectedProgram = programs.find((p) => p.id === selectedId)
    const wishlistPrograms = programs.filter((p) => wishlistIds.includes(p.id) && p.id !== selectedId)
    const remainingPrograms = programs.filter((p) => !wishlistIds.includes(p.id) && p.id !== selectedId)

    const filteredPrograms = remainingPrograms.filter((program) => {
        const countryMatch = !appliedCountry || program.host_country.toLowerCase().includes(appliedCountry.toLowerCase())
        const cost = program.tuition_cost ? Number(program.tuition_cost) : 0
        const costMatch = !appliedMaxCost || cost <= Number(appliedMaxCost)
        return countryMatch && costMatch
    })

    if (loading) return <div className="programs-page"><p>Loading programs...</p></div>

    return (
        <div className="programs-page">
            <h2 className="page-title">Study Abroad Programs</h2>
            {error && <p className="auth-error">{error}</p>}

            <div className={`section-box planned-section ${isSelecting ? 'is-selecting' : ''}`}>
                <div className="section-header-bar">Selected Program</div>
                {selectedProgram && (
                    <div className="program-card">
                        <h3>{selectedProgram.title}</h3>
                        <p>{selectedProgram.host_country} — {selectedProgram.term}</p>
                        <p>Estimated cost: ${Number(selectedProgram.tuition_cost ?? 0).toLocaleString()}</p>
                    </div>
                )}
                {!isSelecting && (
                    <div className="program-action-buttons">
                    <button className="plan-action-button" onClick={() => setIsSelecting(true)}>
                        {selectedProgram ? 'Change Program' : 'Select a Program'}
                    </button>
                
                <Link to="/compare-programs" className="plan-action-button">
                    Compare Programs
                </Link>
            </div>
            )}
            </div>
            <div className="section-box wishlist-section">
                <div className="section-header-bar">Wishlist</div>
                {wishlistPrograms.length === 0 ? (
                    <p className="empty-note">No wishlisted programs yet.</p>
                ) : (
                    <div className="programs-grid">
                        {wishlistPrograms.map((program) => (
                            <ProgramCard
                                key={program.id}
                                program={program}
                                isWishlisted={true}
                                showSelectButton={isSelecting}
                                onToggleWishlist={() => toggleWishlist(program.id)}
                                onSelect={() => handleSelect(program.id)}
                            />
                        ))}
                    </div>
                )}
            </div>

            <div className="section-box all-programs-section">
                <div className="section-header-bar all-programs-header">
                    All Programs
                    <button className="filter-toggle-inline" onClick={() => setShowFilters(!showFilters)}>
                        {showFilters ? 'Hide Filters' : 'Filters'}
                    </button>
                </div>

                {showFilters && (
                    <div className="filter-panel">
                        <div className="filter-field">
                            <label>Country</label>
                            <input type="text" placeholder="e.g. Japan" value={countryInput} onChange={(e) => setCountryInput(e.target.value)} />
                        </div>
                        <div className="filter-field">
                            <label>Max Cost ($)</label>
                            <input type="number" placeholder="e.g. 12000" value={maxCostInput} onChange={(e) => setMaxCostInput(e.target.value)} />
                        </div>
                        <div className="filter-actions">
                            <button onClick={() => { setAppliedCountry(countryInput); setAppliedMaxCost(maxCostInput) }}>Apply Filters</button>
                            <button onClick={() => { setCountryInput(''); setMaxCostInput(''); setAppliedCountry(''); setAppliedMaxCost('') }} className="filter-clear">Clear</button>
                        </div>
                    </div>
                )}

                <div className="programs-grid">
                    {remainingPrograms.length === 0 ? (
                        <p className="empty-note">You've wishlisted or selected every program!</p>
                    ) : filteredPrograms.length === 0 ? (
                        <p>No programs match your filters.</p>
                    ) : (
                        filteredPrograms.map((program) => (
                            <ProgramCard
                                key={program.id}
                                program={program}
                                isWishlisted={wishlistIds.includes(program.id)}
                                showSelectButton={isSelecting}
                                onToggleWishlist={() => toggleWishlist(program.id)}
                                onSelect={() => handleSelect(program.id)}
                            />
                        ))
                    )}
                </div>
            </div>

            <Link to="/dashboard" className="back-button">← Dashboard</Link>

            {isSelecting && (
                <div className="cancel-bar">
                    <button onClick={() => setIsSelecting(false)}>Cancel</button>
                </div>
            )}
        </div>
    )
}

/**
 * ProgramsList.tsx shows all mock study abroad programs, split into three
 * boxed sections: the user's one selected ("planned") program, their
 * wishlisted programs, and everything else. Hearting moves a program into
 * the wishlist; selecting moves it into the planned slot. A program only
 * ever lives in one section at a time.
 */

import { useState } from 'react'
import { Link } from 'react-router'
import { mockPrograms, type Program } from '../mockData'
import './ProgramsList.css'

interface ProgramCardProps {
    program: Program
    isWishlisted: boolean
    showSelectButton: boolean
    onToggleWishlist: () => void
    onSelect: () => void
}

// one reusable card, shared by the wishlist and all-programs sections
function ProgramCard({ program, isWishlisted, showSelectButton, onToggleWishlist, onSelect }: ProgramCardProps) {
    return (
        <div className="program-card">
            <div className="program-card-header">
                <div>
                    <h3>{program.name}</h3>
                    <p>{program.country} — {program.term}</p>
                    <p>Estimated cost: ${program.cost.toLocaleString()}</p>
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
    const [showFilters, setShowFilters] = useState<boolean>(false)
    const [countryInput, setCountryInput] = useState<string>('')
    const [maxCostInput, setMaxCostInput] = useState<string>('')
    const [appliedCountry, setAppliedCountry] = useState<string>('')
    const [appliedMaxCost, setAppliedMaxCost] = useState<string>('')

    const [wishlistIds, setWishlistIds] = useState<string[]>(() => {
        const saved = localStorage.getItem('wishlist_programs')
        return saved ? JSON.parse(saved) : []
    })
    const [selectedId, setSelectedId] = useState<string | null>(() =>
        localStorage.getItem('selected_program')
    )

    // true while the "pick a program" ui is active, covers both the empty
    // state (Select a Program) and the change state (Change Program)
    const [isSelecting, setIsSelecting] = useState<boolean>(false)

    function toggleWishlist(id: string) {
        const updated = wishlistIds.includes(id)
            ? wishlistIds.filter((w) => w !== id)
            : [...wishlistIds, id]
        setWishlistIds(updated)
        localStorage.setItem('wishlist_programs', JSON.stringify(updated))
    }

    function handleSelect(id: string) {
        setSelectedId(id)
        localStorage.setItem('selected_program', id)
        setIsSelecting(false)
    }

    function cancelSelecting() {
        setIsSelecting(false)
    }

    function handleApplyFilters() {
        setAppliedCountry(countryInput)
        setAppliedMaxCost(maxCostInput)
    }

    function handleClearFilters() {
        setCountryInput('')
        setMaxCostInput('')
        setAppliedCountry('')
        setAppliedMaxCost('')
    }

    const selectedProgram = mockPrograms.find((p) => p.id === selectedId)

    const wishlistPrograms = mockPrograms.filter(
        (p) => wishlistIds.includes(p.id) && p.id !== selectedId
    )

    // everything left over after wishlist/selected are removed, before filters apply
    const remainingPrograms = mockPrograms.filter(
        (p) => !wishlistIds.includes(p.id) && p.id !== selectedId
    )

    const filteredPrograms = remainingPrograms.filter((program) => {
        const countryMatch = !appliedCountry || program.country.toLowerCase().includes(appliedCountry.toLowerCase())
        const costMatch = !appliedMaxCost || program.cost <= Number(appliedMaxCost)
        return countryMatch && costMatch
    })

    return (
        <div className="programs-page">
            <h2 className="page-title">Study Abroad Programs</h2>

            <div className={`section-box planned-section ${isSelecting ? 'is-selecting' : ''}`}>
                <div className="section-header-bar">Selected Program</div>
                {selectedProgram && (
                    <div className="program-card">
                        <h3>{selectedProgram.name}</h3>
                        <p>{selectedProgram.country} — {selectedProgram.term}</p>
                        <p>Estimated cost: ${selectedProgram.cost.toLocaleString()}</p>
                    </div>
                )}
                {!isSelecting && (
                    <button className="plan-action-button" onClick={() => setIsSelecting(true)}>
                        {selectedProgram ? 'Change Program' : 'Select a Program'}
                    </button>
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
                            <button onClick={handleApplyFilters}>Apply Filters</button>
                            <button onClick={handleClearFilters} className="filter-clear">Clear</button>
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
                    <button onClick={cancelSelecting}>Cancel</button>
                </div>
            )}
        </div>
    )
}
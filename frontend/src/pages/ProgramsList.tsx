/**
 * ProgramsList.tsx shows all mock study abroad programs by default. The
 * filter panel is hidden until the user opens it, and filters only apply
 * when "Apply Filters" is clicked
 */

import { useState } from 'react'
import { Link } from 'react-router'
import { mockPrograms } from '../mockData'
import './ProgramsList.css'

export default function ProgramsList() {
    const [showFilters, setShowFilters] = useState<boolean>(false)
    const [countryInput, setCountryInput] = useState<string>('')
    const [maxCostInput, setMaxCostInput] = useState<string>('')

    // the filters actually applied to the list and only updates on "Apply Filters",
    // so typing doesn't change the list until the user confirms
    const [appliedCountry, setAppliedCountry] = useState<string>('')
    const [appliedMaxCost, setAppliedMaxCost] = useState<string>('')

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

    const filteredPrograms = mockPrograms.filter((program) => {
        const countryMatch = !appliedCountry || program.country.toLowerCase().includes(appliedCountry.toLowerCase())
        const costMatch = !appliedMaxCost || program.cost <= Number(appliedMaxCost)
        return countryMatch && costMatch
    })

    return (
        <div className="programs-page">
            <h2>Study Abroad Programs</h2>

            <button className="filter-toggle" onClick={() => setShowFilters(!showFilters)}>
                {showFilters ? 'Hide Filters' : 'Filters'}
            </button>

            {showFilters && (
                <div className="filter-panel">
                    <div className="filter-field">
                        <label>Country</label>
                        <input
                            type="text"
                            placeholder="e.g. Japan"
                            value={countryInput}
                            onChange={(e) => setCountryInput(e.target.value)}
                        />
                    </div>
                    <div className="filter-field">
                        <label>Max Cost ($)</label>
                        <input
                            type="number"
                            placeholder="e.g. 12000"
                            value={maxCostInput}
                            onChange={(e) => setMaxCostInput(e.target.value)}
                        />
                    </div>
                    <div className="filter-actions">
                        <button onClick={handleApplyFilters}>Apply Filters</button>
                        <button onClick={handleClearFilters} className="filter-clear">Clear</button>
                    </div>
                </div>
            )}

            <div className="programs-list">
                {filteredPrograms.length === 0 ? (
                    <p>No programs match your filters.</p>
                ) : (
                    filteredPrograms.map((program) => (
                        <div key={program.id} className="program-card">
                            <h3>{program.name}</h3>
                            <p>{program.country} — {program.term}</p>
                            <p>Estimated cost: ${program.cost.toLocaleString()}</p>
                        </div>
                    ))
                )}
            </div>

            <Link to="/dashboard">Back to dashboard</Link>
        </div>
    )
}
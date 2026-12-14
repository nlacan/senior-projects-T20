/**
 * ComparePrograms.tsx allows users to select two study abroad programs
 * and compare their information side by side. Program data is retrieved
 * from the Django backend, including location, university, term, tuition
 * cost, and description. Matching and different attributes are highlighted
 * using different colors, with validation for invalid selections and
 * handling for missing program information.
 */

import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router'
import { getPrograms, comparePrograms } from '../api'
import type { BackendProgram, ProgramCompareResponse } from '../api'
import './ComparePrograms.css'

export default function ComparePrograms() {

    const navigate = useNavigate()

    // Store available programs
    const [programs, setPrograms] = useState<BackendProgram[]>([])

    // Store selected program IDs
    const [firstId, setFirstId] = useState('')
    const [secondId, setSecondId] = useState('')

    // Store comparison results
    const [comparison, setComparison] =
        useState<ProgramCompareResponse | null>(null)

    // Store loading status and errors
    const [loading, setLoading] = useState(false)
    const [loadingPrograms, setLoadingPrograms] = useState(true)
    const [error, setError] = useState('')

    // Retrieve programs from the database
    useEffect(() => {
        getPrograms()
            .then(data => setPrograms(data))
            .catch(err => setError(err.message))
            .finally(() => setLoadingPrograms(false))
    }, [])

    // Compare the selected programs
    const handleCompare = async () => {

        setError('')
        setComparison(null)

        // Check if both programs are selected
        if (!firstId || !secondId) {
            setError('Please select two programs.')
            return
        }

        // Check if the same program is selected
        if (firstId === secondId) {
            setError('Please select two different programs.')
            return
        }

        setLoading(true)

        try {
            const data = await comparePrograms(
                Number(firstId),
                Number(secondId)
            )

            setComparison(data)

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : 'Unable to compare programs.'
            )
        } finally {
            setLoading(false)
        }
    }

    // Handle missing program information
    const formatValue = (value: string | null) => {
        if (value === null || value === '') {
            return 'Not available'
        }

        return value
    }

    // Format tuition costs
    const formatCost = (cost: string | null) => {
        if (cost === null || cost === '') {
            return 'Not available'
        }

        return '$' + Number(cost).toLocaleString()
    }

    // Highlight matching and different attributes
    const compareValues = (
        first: string | null,
        second: string | null
    ) => {
        if (!first || !second) {
            return ''
        }

        if (first === second) {
            return 'compare-match'
        }

        return 'compare-difference'
    }

    return (
        <div className="compare-page">

            <h1 className="compare-title">
                Compare Programs
            </h1>

            <div className="compare-section">

                <div className="compare-header">
                    Select Two Study Abroad Programs
                </div>

                {loadingPrograms && <p>Loading programs...</p>}

                <div className="compare-selectors">

                    {/* First program dropdown */}
                    <div className="compare-field">

                        <label htmlFor="first-program">
                            Program 1
                        </label>

                        <select
                            id="first-program"
                            value={firstId}
                            disabled={loading || loadingPrograms}
                            onChange={e => {
                                setFirstId(e.target.value)
                                setComparison(null)
                                setError('')
                            }}
                        >
                            <option value="">
                                Select a program
                            </option>

                            {programs.map(program => (
                                <option
                                    key={program.id}
                                    value={program.id}
                                >
                                    {program.title}
                                </option>
                            ))}

                        </select>

                    </div>

                    {/* Second program dropdown */}
                    <div className="compare-field">

                        <label htmlFor="second-program">
                            Program 2
                        </label>

                        <select
                            id="second-program"
                            value={secondId}
                            disabled={loading || loadingPrograms}
                            onChange={e => {
                                setSecondId(e.target.value)
                                setComparison(null)
                                setError('')
                            }}
                        >
                            <option value="">
                                Select a program
                            </option>

                            {programs.map(program => (
                                <option
                                    key={program.id}
                                    value={program.id}
                                >
                                    {program.title}
                                </option>
                            ))}

                        </select>

                    </div>

                </div>

                {/* Compare button */}
                <button
                    className="compare-button"
                    onClick={handleCompare}
                    disabled={loading || loadingPrograms}
                >
                    {loading ? 'Comparing...' : 'Compare Programs'}
                </button>

                {/* Display errors */}
                {error && (
                    <p className="compare-error" role="alert">
                        {error}
                    </p>
                )}

                {/* Display comparison results */}
                {comparison && (

                    <div className="compare-results">

                        <p>Blue: Matching attributes</p>
                        <p>Yellow: Different attributes</p>

                        <table className="compare-table">

                            <thead>
                                <tr>
                                    <th>Attribute</th>
                                    <th>
                                        {comparison.first_program.title}
                                    </th>
                                    <th>
                                        {comparison.second_program.title}
                                    </th>
                                </tr>
                            </thead>

                            <tbody>

                                {/* Compare countries */}
                                <tr className={compareValues(
                                    comparison.first_program.host_country,
                                    comparison.second_program.host_country
                                )}>
                                    <th scope="row">Country</th>
                                    <td>
                                        {formatValue(comparison.first_program.host_country)}
                                    </td>
                                    <td>
                                        {formatValue(comparison.second_program.host_country)}
                                    </td>
                                </tr>

                                {/* Compare cities */}
                                <tr className={compareValues(
                                    comparison.first_program.host_city,
                                    comparison.second_program.host_city
                                )}>
                                    <th scope="row">City</th>
                                    <td>
                                        {formatValue(comparison.first_program.host_city)}
                                    </td>
                                    <td>
                                        {formatValue(comparison.second_program.host_city)}
                                    </td>
                                </tr>

                                {/* Compare universities */}
                                <tr className={compareValues(
                                    comparison.first_program.university_name,
                                    comparison.second_program.university_name
                                )}>
                                    <th scope="row">University</th>
                                    <td>
                                        {formatValue(comparison.first_program.university_name)}
                                    </td>
                                    <td>
                                        {formatValue(comparison.second_program.university_name)}
                                    </td>
                                </tr>

                                {/* Compare terms */}
                                <tr className={compareValues(
                                    comparison.first_program.term,
                                    comparison.second_program.term
                                )}>
                                    <th scope="row">Term</th>
                                    <td>
                                        {formatValue(comparison.first_program.term)}
                                    </td>
                                    <td>
                                        {formatValue(comparison.second_program.term)}
                                    </td>
                                </tr>

                                {/* Compare tuition costs */}
                                <tr className={compareValues(
                                    comparison.first_program.tuition_cost,
                                    comparison.second_program.tuition_cost
                                )}>
                                    <th scope="row">Tuition Cost</th>
                                    <td>
                                        {formatCost(comparison.first_program.tuition_cost)}
                                    </td>
                                    <td>
                                        {formatCost(comparison.second_program.tuition_cost)}
                                    </td>
                                </tr>

                                {/* Compare descriptions */}
                                <tr className={compareValues(
                                    comparison.first_program.description,
                                    comparison.second_program.description
                                )}>
                                    <th scope="row">Description</th>
                                    <td>
                                        {formatValue(comparison.first_program.description)}
                                    </td>
                                    <td>
                                        {formatValue(comparison.second_program.description)}
                                    </td>
                                </tr>

                            </tbody>

                        </table>

                    </div>
                )}

            </div>

            {/* Return to dashboard */}
            <button
                className="compare-back"
                onClick={() => navigate('/dashboard')}
            >
                Back to Dashboard
            </button>

        </div>
    )
}
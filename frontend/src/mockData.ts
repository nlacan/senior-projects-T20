/**
 * mockData.ts contains mock data for testing and dev of frontend 
 * components. Not used in production
 */

// ==============================================
// shapes of static mock data
// ==============================================

export interface Scholarship {
    id: string
    name: string
    amount: number
    applyUrl: string
}

export interface BudgetItem {
    label: string
    amount: number
}

export interface Program {
    id: string
    name: string
    country: string
    term: string
    cost: number
    scholarships: Scholarship[]
    budget: BudgetItem[]
}

// ==============================================
// actual mock data
// ==============================================

export const mockPrograms: Program[] = [
    {
        id: '1',
        name: 'Tokyo Tech Exchange',
        country: 'Japan',
        term: 'Fall 2027',
        cost: 12000,
        scholarships: [
            { id: 's1', name: 'Global Scholars Award', amount: 2000, applyUrl: 'https://example.com/apply/global-scholars' },
            { id: 's2', name: 'STEM Abroad Grant', amount: 3000, applyUrl: 'https://example.com/apply/stem-abroad' },
        ],
        budget: [
            { label: 'Tuition', amount: 8000 },
            { label: 'Housing', amount: 2400 },
            { label: 'Flights', amount: 900 },
            { label: 'Daily Expenses', amount: 1200 },
        ],
    },
    {
        id: '2',
        name: 'Barcelona Engineering Exchange',
        country: 'Spain',
        term: 'Spring 2027',
        cost: 9500,
        scholarships: [
            { id: 's3', name: 'European Studies Fund', amount: 1500, applyUrl: 'https://example.com/apply/european-studies' },
        ],
        budget: [
            { label: 'Tuition', amount: 6000 },
            { label: 'Housing', amount: 1800 },
            { label: 'Flights', amount: 700 },
            { label: 'Daily Expenses', amount: 1000 },
        ],
    },
]
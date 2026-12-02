/**
 * mockData.ts contains mock data for testing and dev of frontend 
 * components. Not used in production
 */

// ==============================================
// shapes of static mock data
// ==============================================

export interface Program {
    id: string
    name: string
    country: string
    term: string
    cost: number
}

export interface Scholarship {
    id: string
    name: string
    country: string
    minGpa: number
    major: string
    amount: number
}

// ==============================================
// actual mock data
// ==============================================

export const mockPrograms: Program[] = [
    { id: '1', name: 'Study in Tokyo', country: 'Japan', term: 'Fall 2027', cost: 12000 },
    { id: '2', name: 'Barcelona Immersion', country: 'Spain', term: 'Spring 2027', cost: 9500 },
    { id: '3', name: 'London Business Semester', country: 'UK', term: 'Fall 2027', cost: 15000 },
    { id: '4', name: 'Seoul Tech Exchange', country: 'South Korea', term: 'Spring 2027', cost: 11000 },
]

export const mockScholarships: Scholarship[] = [
    { id: '1', name: 'Global Scholars Award', country: 'Japan', minGpa: 3.0, major: 'Any', amount: 2000 },
    { id: '2', name: 'STEM Abroad Grant', country: 'South Korea', minGpa: 3.3, major: 'Computer Science', amount: 3000 },
    { id: '3', name: 'European Studies Fund', country: 'Spain', minGpa: 2.5, major: 'Any', amount: 1500 },
    { id: '4', name: 'Business Leaders Scholarship', country: 'UK', minGpa: 3.5, major: 'Business', amount: 4000 },
]
import { useState } from 'react';
import { searchEpisodes } from '../api';

export function useSearch(userId) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  async function search(q) {
    const searchQuery = q || query;
    if (!searchQuery.trim()) return;
    setLoading(true);
    try {
      const data = await searchEpisodes(searchQuery, userId);
      setResults(data.results || []);
    } catch (err) {
      console.error('Search failed:', err);
      setResults([]);
    } finally {
      setLoading(false);
    }
  }

  return { query, setQuery, results, loading, search };
}

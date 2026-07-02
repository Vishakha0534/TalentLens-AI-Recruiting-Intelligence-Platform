import { useQuery } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Loader2, ExternalLink, ChevronRight, AlertTriangle } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';

export default function Candidates() {
    const location = useLocation();
    const rankingId = location.state?.rankingId || 1; // Default to 1

    const { data, isLoading, error } = useQuery({
        queryKey: ['rankings', rankingId, 'top'],
        queryFn: async () => {
            const res = await apiClient.get(`/rankings/${rankingId}/top`);
            return res.data;
        },
    });

    if (isLoading) {
        return (
            <div className="flex flex-col items-center justify-center p-20 animate-in fade-in duration-500">
                <Loader2 className="w-10 h-10 animate-spin text-primary mb-4" />
                <h2 className="text-xl font-medium text-muted-foreground">Evaluating Talent Pool...</h2>
            </div>
        );
    }

    if (error) {
        return (
            <div className="p-8 border border-destructive/20 bg-destructive/10 rounded-lg max-w-2xl mx-auto mt-10">
                <h2 className="text-destructive text-lg font-bold flex items-center"><AlertTriangle className="mr-2" /> Error loading candidates</h2>
                <p className="text-muted-foreground mt-2">Could not fetch rankings from the backend. Make sure the server is running and a ranking job has been executed.</p>
            </div>
        );
    }

    const candidates = data?.top_candidates || [];

    return (
        <div className="space-y-6 animate-in fade-in duration-500">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">Ranked Candidates</h1>
                    <p className="text-muted-foreground mt-2">Top evaluated talent mapped to semantic role context and behavioral signals.</p>
                </div>
                <div className="flex space-x-3">
                    <Link to="/app/compare">
                        <Button variant="outline" className="shadow-sm">Compare Candidates</Button>
                    </Link>
                    <Link to={`/app/analytics`}>
                        <Button className="shadow-sm">Recruiter Brief <ChevronRight className="w-4 h-4 ml-1" /></Button>
                    </Link>
                </div>
            </div>

            <Card className="border-border/50 bg-card/40 backdrop-blur shadow-xl">
                <CardHeader>
                    <CardTitle>Top Results</CardTitle>
                    <CardDescription>Generated for Ranking Job #{rankingId} • {data?.pipeline_stats?.total_candidates || candidates.length} candidates evaluated.</CardDescription>
                </CardHeader>
                <CardContent>
                    {candidates.length === 0 ? (
                        <div className="text-center py-10 text-muted-foreground">No candidates found in this ranking.</div>
                    ) : (
                        <div className="rounded-md border border-border/50 overflow-hidden bg-background/50">
                            <Table>
                                <TableHeader className="bg-muted/40">
                                    <TableRow>
                                        <TableHead className="w-[80px] text-center">Rank</TableHead>
                                        <TableHead>Candidate</TableHead>
                                        <TableHead>Compatibility</TableHead>
                                        <TableHead>Key Strength</TableHead>
                                        <TableHead>Primary Gap</TableHead>
                                        <TableHead className="text-right">Action</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {candidates.map((cand: any, i: number) => (
                                        <TableRow key={cand.candidate_id} className="group hover:bg-muted/20 transition-colors">
                                            <TableCell className="font-bold text-center">
                                                <span className={`inline-flex items-center justify-center w-8 h-8 rounded-full ${i < 3 ? 'bg-primary/20 text-primary border border-primary/30' : 'bg-muted text-muted-foreground'}`}>
                                                    {cand.rank}
                                                </span>
                                            </TableCell>
                                            <TableCell>
                                                <div className="font-medium text-foreground">{cand.candidate_id}</div>
                                                {cand.is_honeypot && (
                                                    <Badge variant="destructive" className="mt-1 text-[10px] py-0 px-1">HONEYPOT</Badge>
                                                )}
                                            </TableCell>
                                            <TableCell>
                                                <div className="flex flex-col">
                                                    <span className="font-semibold text-primary">{(cand.score * 100).toFixed(1)}%</span>
                                                    {/* Visual progress bar */}
                                                    <div className="w-full h-1.5 bg-muted mt-1 rounded-full overflow-hidden">
                                                        <motion.div
                                                            initial={{ width: 0 }}
                                                            animate={{ width: `${cand.score * 100}%` }}
                                                            transition={{ duration: 1, delay: i * 0.1 }}
                                                            className="h-full bg-primary"
                                                        />
                                                    </div>
                                                </div>
                                            </TableCell>
                                            <TableCell className="text-sm text-emerald-500 font-medium max-w-[250px] truncate" title={cand.top_strength}>
                                                {cand.top_strength}
                                            </TableCell>
                                            <TableCell className="text-sm text-destructive font-medium max-w-[250px] truncate" title={cand.top_gap}>
                                                {cand.top_gap}
                                            </TableCell>
                                            <TableCell className="text-right">
                                                <Link to={`/app/candidates/${cand.candidate_id}`}>
                                                    <Button variant="ghost" size="sm" className="opacity-0 group-hover:opacity-100 transition-opacity">
                                                        View <ExternalLink className="ml-1 w-3 h-3" />
                                                    </Button>
                                                </Link>
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </div>
                    )}
                </CardContent>
            </Card>
        </div>
    );
}

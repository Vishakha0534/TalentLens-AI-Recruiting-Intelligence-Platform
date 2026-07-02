import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Loader2, ArrowRight, GitCommit } from 'lucide-react';

export default function Comparison() {
    const rankingId = 1;
    const [cand1, setCand1] = useState('can_101');
    const [cand2, setCand2] = useState('can_405');

    const { data: deltaData, mutate: runDelta, isPending } = useMutation({
        mutationFn: async () => {
            const res = await apiClient.get(`/rankings/${rankingId}/delta/${cand1}/${cand2}`);
            return res.data;
        }
    });

    return (
        <div className="space-y-6 animate-in fade-in duration-500 pb-20">
            <div>
                <h1 className="text-3xl font-bold tracking-tight">Delta Analysis</h1>
                <p className="text-muted-foreground mt-2">Compare two candidates side-by-side with exact dimensional deltas.</p>
            </div>

            <Card className="border-border/50 bg-card/40 backdrop-blur shadow-md">
                <CardHeader>
                    <CardTitle>Select Candidates</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="flex flex-col md:flex-row items-end gap-4">
                        <div className="w-full md:w-1/3 space-y-1.5">
                            <label className="text-sm font-medium">Candidate A (ID)</label>
                            <Input value={cand1} onChange={e => setCand1(e.target.value)} placeholder="e.g. can_101" />
                        </div>
                        <div className="w-full md:w-1/3 space-y-1.5">
                            <label className="text-sm font-medium">Candidate B (ID)</label>
                            <Input value={cand2} onChange={e => setCand2(e.target.value)} placeholder="e.g. can_405" />
                        </div>
                        <Button onClick={() => runDelta()} disabled={!cand1 || !cand2 || isPending} className="w-full md:w-auto px-8">
                            {isPending ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <GitCommit className="w-4 h-4 mr-2" />}
                            Analyze Delta
                        </Button>
                    </div>
                </CardContent>
            </Card>

            {deltaData && (
                <Card className="border-border/50 bg-card/40 backdrop-blur shadow-xl mt-6">
                    <CardHeader>
                        <CardTitle>Dimension Delta Matrix</CardTitle>
                        <CardDescription>Comparison between {deltaData.candidate_a} and {deltaData.candidate_b}</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <div className="rounded-md border border-border/50 bg-background/50 overflow-hidden">
                            <Table>
                                <TableHeader className="bg-muted/40">
                                    <TableRow>
                                        <TableHead>Dimension</TableHead>
                                        <TableHead className="text-center">{deltaData.candidate_a}</TableHead>
                                        <TableHead className="text-center">{deltaData.candidate_b}</TableHead>
                                        <TableHead className="text-right">Advantage</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {Object.entries(deltaData.deltas).map(([dim, details]: [string, any]) => (
                                        <TableRow key={dim}>
                                            <TableCell className="font-medium capitalize">{dim.replace(/_/g, ' ')}</TableCell>
                                            <TableCell className="text-center">{(details.a * 100).toFixed(0)}%</TableCell>
                                            <TableCell className="text-center">{(details.b * 100).toFixed(0)}%</TableCell>
                                            <TableCell className="text-right font-medium">
                                                {details.winner === 'tie' ? (
                                                    <span className="text-muted-foreground">Tie</span>
                                                ) : (
                                                    <span className={details.winner === 'A' ? 'text-blue-500' : 'text-purple-500'}>
                                                        {details.winner === 'A' ? deltaData.candidate_a : deltaData.candidate_b}
                                                        <span className="ml-2 text-xs bg-muted/50 px-1.5 py-0.5 rounded">
                                                            +{(details.raw_delta * 100).toFixed(0)}%
                                                        </span>
                                                    </span>
                                                )}
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </div>

                        <div className="mt-8 p-6 bg-gradient-to-r from-primary/10 to-blue-500/10 rounded-xl border border-primary/20">
                            <h4 className="font-bold flex items-center mb-2"><ArrowRight className="w-4 h-4 mr-2" /> Conclusion</h4>
                            <p className="text-sm font-medium text-foreground/90">{deltaData.summary}</p>
                        </div>
                    </CardContent>
                </Card>
            )}
        </div>
    );
}

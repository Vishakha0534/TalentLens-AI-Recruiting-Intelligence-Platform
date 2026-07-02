import { useQuery } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Loader2, AlertTriangle, ArrowLeft, CheckCircle2, ShieldAlert } from 'lucide-react';
import { useParams, Link } from 'react-router-dom';
import { motion } from 'framer-motion';

export default function CandidateDetails() {
    const { id } = useParams();
    const rankingId = 1; // Assuming global ranking 1

    const { data, isLoading, error } = useQuery({
        queryKey: ['candidates', rankingId, id],
        queryFn: async () => {
            // If we don't have this particular endpoint mapped from standard routing, we'll hit report generator
            const res = await apiClient.get(`/rankings/${rankingId}/candidates/${id}/report`);
            return res.data;
        },
    });

    if (isLoading) {
        return (
            <div className="flex flex-col items-center justify-center p-20 animate-in fade-in duration-500">
                <Loader2 className="w-10 h-10 animate-spin text-primary mb-4" />
                <h2 className="text-xl font-medium text-muted-foreground">Loading Evaluation Report...</h2>
            </div>
        );
    }

    if (error || !data) {
        return (
            <div className="p-8 border border-destructive/20 bg-destructive/10 rounded-lg max-w-2xl mx-auto mt-10">
                <h2 className="text-destructive text-lg font-bold flex items-center"><AlertTriangle className="mr-2" /> Error loading profile</h2>
                <p className="text-muted-foreground mt-2">Could not fetch candidate evaluation from the backend.</p>
            </div>
        );
    }

    const dims = data.scoring_summary?.dimension_scores || {};
    const isHoneypot = data.is_honeypot;

    return (
        <div className="space-y-6 animate-in fade-in duration-500 pb-20">
            <div className="flex items-center space-x-4 mb-2">
                <Link to="/app/candidates">
                    <Button variant="ghost" size="icon" className="rounded-full shadow-sm bg-muted/20 border border-border/50">
                        <ArrowLeft className="w-4 h-4" />
                    </Button>
                </Link>
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">{data.candidate_id}</h1>
                    <p className="text-muted-foreground mt-1 flex items-center space-x-2">
                        <span>Rank #{data.rank} of {data.total_candidates}</span>
                        <span className="w-1 h-1 rounded-full bg-border" />
                        <span className="font-semibold text-primary">{(data.overall_score * 100).toFixed(1)}% Match</span>
                    </p>
                </div>
            </div>

            {isHoneypot && (
                <div className="bg-destructive/10 border border-destructive/30 p-4 rounded-xl flex items-start space-x-3">
                    <ShieldAlert className="w-5 h-5 text-destructive flex-shrink-0 mt-0.5" />
                    <div>
                        <h4 className="text-destructive font-semibold">Synthetic Profile Detected</h4>
                        <p className="text-sm text-destructive/80 mt-1">
                            This profile triggered honeypot rules and is likely a synthetic/fake application.
                        </p>
                    </div>
                </div>
            )}

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Main Details Panel */}
                <div className="lg:col-span-2 space-y-6">
                    <Card className="border-border/50 bg-card/40 backdrop-blur shadow-xl overflow-hidden relative">
                        <div className="absolute top-0 right-0 p-6 opacity-10 blur-xl">
                            <div className="w-32 h-32 bg-primary rounded-full" />
                        </div>
                        <CardHeader>
                            <CardTitle>Evaluation Overview</CardTitle>
                        </CardHeader>
                        <CardContent>
                            <p className="text-foreground/90 font-medium leading-relaxed mb-6">
                                {data.explainability?.recommendation_rationale}
                            </p>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="space-y-3">
                                    <h4 className="flex items-center text-sm font-bold text-emerald-500 uppercase tracking-wider">
                                        <CheckCircle2 className="w-4 h-4 mr-1.5" /> Key Strengths
                                    </h4>
                                    <ul className="space-y-2">
                                        {data.explainability?.strengths?.map((str: string, i: number) => (
                                            <li key={i} className="text-sm text-muted-foreground flex items-start">
                                                <span className="mr-2 text-emerald-500 mt-0.5">•</span>
                                                <span>{str}</span>
                                            </li>
                                        ))}
                                    </ul>
                                </div>

                                <div className="space-y-3">
                                    <h4 className="flex items-center text-sm font-bold text-destructive uppercase tracking-wider">
                                        <AlertTriangle className="w-4 h-4 mr-1.5" /> Primary Gaps
                                    </h4>
                                    <ul className="space-y-2">
                                        {data.explainability?.gaps?.map((gap: string, i: number) => (
                                            <li key={i} className="text-sm text-muted-foreground flex items-start">
                                                <span className="mr-2 text-destructive mt-0.5">•</span>
                                                <span>{gap}</span>
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            </div>
                        </CardContent>
                    </Card>

                    <Card className="border-border/50 bg-card/40 backdrop-blur shadow-xl">
                        <CardHeader>
                            <CardTitle>Skills & Experience Match</CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-6">
                            <div>
                                <h4 className="text-sm font-medium text-muted-foreground mb-3">Technical Match</h4>
                                <div className="flex flex-wrap gap-2">
                                    {data.technical_assessment?.matched_required?.map((skill: string) => (
                                        <Badge key={skill} variant="secondary" className="bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20">{skill}</Badge>
                                    ))}
                                    {data.technical_assessment?.missing_required?.map((skill: string) => (
                                        <Badge key={skill} variant="outline" className="border-destructive/30 text-destructive">{skill} (Missing)</Badge>
                                    ))}
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4 pt-4 border-t border-border/50">
                                <div>
                                    <h4 className="text-sm font-medium text-muted-foreground">Years of Experience</h4>
                                    <p className="text-xl font-bold mt-1">{data.experience_assessment?.years_of_experience || 0} years</p>
                                </div>
                                <div>
                                    <h4 className="text-sm font-medium text-muted-foreground">Available To Start</h4>
                                    <p className="text-xl font-bold mt-1">{data.availability_assessment?.notice_period_days || "Unknown"} days</p>
                                </div>
                            </div>
                        </CardContent>
                    </Card>
                </div>

                {/* Sidebar Panel: Dimension Breakdown */}
                <div className="space-y-6">
                    <Card className="border-border/50 bg-card/40 backdrop-blur shadow-xl">
                        <CardHeader>
                            <CardTitle>Score Breakdown</CardTitle>
                            <CardDescription>Multi-agent evaluation mapped to 10 dimensions.</CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            {Object.entries(dims).map(([dim, score]: [string, any], index) => {
                                const pct = (score * 100);
                                const weight = data.scoring_summary?.weights_applied?.[dim] || 0;
                                return (
                                    <div key={dim}>
                                        <div className="flex justify-between text-sm mb-1.5">
                                            <span className="font-medium capitalize text-muted-foreground">{dim.replace(/_/g, ' ')}</span>
                                            <span className="font-semibold text-foreground">{pct.toFixed(0)}%</span>
                                        </div>
                                        <div className="w-full bg-muted/50 rounded-full h-1.5 overflow-hidden">
                                            <motion.div
                                                initial={{ width: 0 }}
                                                animate={{ width: `${pct}%` }}
                                                transition={{ duration: 0.8, delay: index * 0.05 }}
                                                className={`h-full ${pct > 75 ? 'bg-emerald-500' : pct > 40 ? 'bg-amber-500' : 'bg-destructive'}`}
                                            />
                                        </div>
                                        {weight > 0 && <div className="text-[10px] text-muted-foreground mt-1 text-right">Weighted {(weight * 100).toFixed(0)}%</div>}
                                    </div>
                                )
                            })}
                        </CardContent>
                    </Card>
                </div>
            </div>
        </div>
    );
}

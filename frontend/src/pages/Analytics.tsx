import { useQuery } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { AlertTriangle, Users, Eye, Search, AlertCircle } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Analytics() {
    const rankingId = 1;

    const { data, isLoading, error } = useQuery({
        queryKey: ['rankings', rankingId, 'summary'],
        queryFn: async () => {
            const res = await apiClient.get(`/rankings/${rankingId}/summary`);
            return res.data;
        },
    });

    if (isLoading) {
        return (
            <div className="flex flex-col items-center p-20 animate-in fade-in duration-500">
                <Loader2 className="w-8 h-8 animate-spin text-primary mb-4" />
                <p className="text-muted-foreground">Loading talent pool analytics...</p>
            </div>
        );
    }

    if (error || !data) {
        return (
            <div className="p-8 border border-destructive/20 bg-destructive/10 rounded-lg max-w-2xl mx-auto mt-10">
                <h2 className="text-destructive font-bold flex items-center"><AlertTriangle className="mr-2" /> Error</h2>
                <p className="text-muted-foreground mt-2">Could not load summary reports.</p>
            </div>
        );
    }

    const { pipeline_stats, top_highlights, key_talent_gaps, location_insights } = data;

    return (
        <div className="space-y-6 animate-in fade-in duration-500 pb-20">
            <div>
                <h1 className="text-3xl font-bold tracking-tight">Recruiter Brief</h1>
                <p className="text-muted-foreground mt-2">High-level pool intelligence and pipeline overview.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {[{ title: "Total Evaluated", value: pipeline_stats?.total_candidates, icon: Users, color: "text-blue-500" },
                { title: "Avg Pool Score", value: `${(pipeline_stats?.average_score * 100).toFixed(1)}%`, icon: Search, color: "text-primary" },
                { title: "Top Candidates", value: pipeline_stats?.top_10_percent_count, icon: Eye, color: "text-emerald-500" },
                { title: "Honeypots Blocked", value: pipeline_stats?.honeypots_identified, icon: AlertCircle, color: "text-destructive" },
                ].map((stat, i) => (
                    <motion.div key={i} initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ delay: i * 0.1 }}>
                        <Card className="border-border/50 bg-card/50 backdrop-blur shadow-sm hover:shadow-md transition-shadow">
                            <CardHeader className="flex flex-row items-center justify-between pb-2">
                                <CardTitle className="text-sm font-medium text-muted-foreground">{stat.title}</CardTitle>
                                <stat.icon className={`h-4 w-4 ${stat.color}`} />
                            </CardHeader>
                            <CardContent>
                                <div className="text-2xl font-bold">{stat.value || 0}</div>
                            </CardContent>
                        </Card>
                    </motion.div>
                ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card className="border-border/50 bg-card/40 backdrop-blur shadow-lg">
                    <CardHeader>
                        <CardTitle>Pool Highlights</CardTitle>
                        <CardDescription>Major themes across your talent pool.</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <ul className="space-y-4">
                            {top_highlights?.map((hl: string, i: number) => (
                                <li key={i} className="flex items-start text-sm">
                                    <div className="w-1.5 h-1.5 rounded-full bg-primary mt-1.5 mr-3 flex-shrink-0" />
                                    <span className="text-foreground/90">{hl}</span>
                                </li>
                            ))}
                        </ul>
                    </CardContent>
                </Card>

                <Card className="border-border/50 bg-card/40 backdrop-blur shadow-lg">
                    <CardHeader>
                        <CardTitle>Identified Talent Gaps</CardTitle>
                        <CardDescription>Areas where the current candidate pool underperforms relative to JD.</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <ul className="space-y-4">
                            {key_talent_gaps?.map((gap: string, i: number) => (
                                <li key={i} className="flex items-start text-sm">
                                    <div className="w-1.5 h-1.5 rounded-full bg-destructive mt-1.5 mr-3 flex-shrink-0" />
                                    <span className="text-foreground/90">{gap}</span>
                                </li>
                            ))}
                        </ul>
                    </CardContent>
                </Card>
            </div>

            <Card className="border-border/50 bg-card/40 backdrop-blur shadow-lg">
                <CardHeader>
                    <CardTitle>Location Distribution</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="flex flex-wrap gap-2">
                        {Object.entries(location_insights || {}).map(([loc, count]: [string, any]) => (
                            <Badge key={loc} variant="outline" className="text-sm py-1 px-3 bg-muted/20">
                                {loc} <span className="ml-2 font-bold text-primary">{count}</span>
                            </Badge>
                        ))}
                    </div>
                </CardContent>
            </Card>
        </div>
    );
}

// Ensure Loader2 is imported since I forgot above
import { Loader2 } from 'lucide-react';

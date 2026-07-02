import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { ArrowRight, UploadCloud, FileText, CheckCircle2 } from 'lucide-react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';

export default function Dashboard() {
    // We can fetch high level stats or just show the entry points
    return (
        <div className="space-y-8 animate-in fade-in duration-500">
            <div>
                <h1 className="text-3xl font-bold tracking-tight">Overview</h1>
                <p className="text-muted-foreground mt-2">Manage your rankings and dataset pipelines.</p>
            </div>

            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                <motion.div whileHover={{ y: -4 }} transition={{ type: "spring", stiffness: 300 }}>
                    <Link to="/app/upload/dataset" className="block relative h-full">
                        <Card className="h-full border-border/60 hover:border-primary/50 transition-colors bg-gradient-to-b from-card to-muted/20 shadow-sm hover:shadow-md cursor-pointer group">
                            <CardHeader className="pb-4">
                                <div className="w-10 h-10 rounded-full bg-blue-500/10 flex items-center justify-center mb-2">
                                    <UploadCloud className="w-5 h-5 text-blue-500" />
                                </div>
                                <CardTitle className="text-lg group-hover:text-primary transition-colors">Upload Dataset</CardTitle>
                                <CardDescription>Ingest candidate profiles into the engine.</CardDescription>
                            </CardHeader>
                            <CardContent>
                                <div className="flex items-center text-sm text-muted-foreground font-medium group-hover:text-primary group-hover:translate-x-1 transition-all">
                                    Get Started <ArrowRight className="ml-1 w-4 h-4" />
                                </div>
                            </CardContent>
                        </Card>
                    </Link>
                </motion.div>

                <motion.div whileHover={{ y: -4 }} transition={{ type: "spring", stiffness: 300 }}>
                    <Link to="/app/upload/jd" className="block relative h-full">
                        <Card className="h-full border-border/60 hover:border-primary/50 transition-colors bg-gradient-to-b from-card to-muted/20 shadow-sm hover:shadow-md cursor-pointer group">
                            <CardHeader className="pb-4">
                                <div className="w-10 h-10 rounded-full bg-purple-500/10 flex items-center justify-center mb-2">
                                    <FileText className="w-5 h-5 text-purple-500" />
                                </div>
                                <CardTitle className="text-lg group-hover:text-primary transition-colors">Upload Job Description</CardTitle>
                                <CardDescription>Upload a JD to begin ranking your talent pool.</CardDescription>
                            </CardHeader>
                            <CardContent>
                                <div className="flex items-center text-sm text-muted-foreground font-medium group-hover:text-primary group-hover:translate-x-1 transition-all">
                                    Get Started <ArrowRight className="ml-1 w-4 h-4" />
                                </div>
                            </CardContent>
                        </Card>
                    </Link>
                </motion.div>

                <motion.div whileHover={{ y: -4 }} transition={{ type: "spring", stiffness: 300 }}>
                    <Link to="/app/candidates" className="block relative h-full">
                        <Card className="h-full border-border/60 hover:border-primary/50 transition-colors bg-gradient-to-b from-card to-muted/20 shadow-sm hover:shadow-md cursor-pointer group">
                            <CardHeader className="pb-4">
                                <div className="w-10 h-10 rounded-full bg-emerald-500/10 flex items-center justify-center mb-2">
                                    <CheckCircle2 className="w-5 h-5 text-emerald-500" />
                                </div>
                                <CardTitle className="text-lg group-hover:text-primary transition-colors">View Rankings</CardTitle>
                                <CardDescription>Explore the intelligence reports and candidate ranks.</CardDescription>
                            </CardHeader>
                            <CardContent>
                                <div className="flex items-center text-sm text-muted-foreground font-medium group-hover:text-primary group-hover:translate-x-1 transition-all">
                                    View Results <ArrowRight className="ml-1 w-4 h-4" />
                                </div>
                            </CardContent>
                        </Card>
                    </Link>
                </motion.div>
            </div>

            {/* Recent Activity Mockup Component */}
            <h3 className="text-xl font-semibold mt-10 mb-4 border-b border-border pb-2">Recent Activity</h3>
            <div className="rounded-xl border bg-card text-card-foreground shadow-sm">
                <div className="p-6 space-y-4">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="flex items-center border-b last:border-0 border-border/60 pb-4 last:pb-0">
                            <div className="w-2 h-2 rounded-full bg-primary mr-4 shadow-[0_0_8px_rgba(59,130,246,0.8)]" />
                            <div className="flex-1 space-y-1">
                                <p className="text-sm font-medium leading-none">Ranked complete for Senior Backend Engineer</p>
                                <p className="text-xs text-muted-foreground">Generated 100 evaluated profiles and recruiter intelligence</p>
                            </div>
                            <div className="text-xs text-muted-foreground">{10 * i} mins ago</div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}

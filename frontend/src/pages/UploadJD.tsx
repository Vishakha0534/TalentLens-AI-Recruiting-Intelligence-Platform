import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { Loader2, Sparkles, CheckCircle2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function UploadJD() {
    const [jdText, setJdText] = useState("");
    const queryClient = useQueryClient();
    const navigate = useNavigate();

    const mutation = useMutation({
        mutationFn: async (text: string) => {
            // Assuming the backend has a /jobs or similar endpoint to ingest a JD text
            // We are mocking the extraction here by sending raw text to the JD ingestor.
            // E.g. POST /jobs/
            const res = await apiClient.post('/jobs/', { raw_text: text });
            return res.data;
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['jobs'] });
            // Usually, after Job Description uploaded, we want to maybe execute ranking if it immediately returns a parsed JD ID
        }
    });

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!jdText.trim()) return;
        mutation.mutate(jdText);
    };

    return (
        <div className="max-w-4xl mx-auto space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div>
                <h1 className="text-3xl font-bold tracking-tight">Job Description</h1>
                <p className="text-muted-foreground mt-2">Paste a job description to extract semantic requirements using the Role Decomposition Agent.</p>
            </div>

            <Card className="border-border/50 bg-card/50 backdrop-blur">
                <form onSubmit={handleSubmit}>
                    <CardHeader>
                        <CardTitle>Raw Job Posting</CardTitle>
                        <CardDescription>The system will automatically extract skills, experience, location, and metadata.</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-2">
                            <Label htmlFor="jd" className="sr-only">Job Description Content</Label>
                            <Textarea
                                id="jd"
                                placeholder="Paste the raw text of the job description here..."
                                className="min-h-[350px] font-mono text-sm bg-muted/30 focus-visible:ring-primary shadow-inner"
                                value={jdText}
                                onChange={(e) => setJdText(e.target.value)}
                            />
                        </div>

                        {mutation.isSuccess && (
                            <div className="mt-6 p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-lg flex items-start space-x-3">
                                <CheckCircle2 className="w-5 h-5 text-emerald-400 mt-0.5 flex-shrink-0" />
                                <div className="text-sm">
                                    <p className="text-emerald-500 font-semibold mb-1">Job Description successfully parsed & stored!</p>
                                    <p className="text-emerald-600/80">
                                        ID: <span className="font-mono bg-emerald-500/10 px-1 rounded">{mutation.data.id}</span> — {mutation.data.title}
                                    </p>
                                    <Button
                                        variant="link"
                                        className="p-0 h-auto text-emerald-400 hover:text-emerald-300 mt-2"
                                        onClick={() => navigate('/app/candidates', { state: { jobId: mutation.data.id } })}
                                    >
                                        View Rankings for this Job &rarr;
                                    </Button>
                                </div>
                            </div>
                        )}
                    </CardContent>
                    <CardFooter className="bg-muted/20 px-6 py-4 border-t border-border/50 flex justify-end">
                        <Button
                            type="submit"
                            disabled={!jdText.trim() || mutation.isPending}
                            className="w-full sm:w-auto shadow-md shadow-primary/20"
                        >
                            {mutation.isPending ? (
                                <>
                                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                    Analyzing JD...
                                </>
                            ) : (
                                <>
                                    <Sparkles className="mr-2 h-4 w-4" />
                                    Decompose & Save
                                </>
                            )}
                        </Button>
                    </CardFooter>
                </form>
            </Card>
        </div>
    );
}

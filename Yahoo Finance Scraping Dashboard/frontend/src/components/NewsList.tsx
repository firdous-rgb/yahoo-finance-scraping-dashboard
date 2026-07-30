import React from "react";
import { Newspaper, ExternalLink, Calendar } from "lucide-react";
import type { NewsArticle } from "../types";

interface NewsListProps {
  news: NewsArticle[];
  isLoading?: boolean;
}

export const NewsList: React.FC<NewsListProps> = ({ news, isLoading }) => {
  return (
    <div className="w-full p-6 rounded-2xl glass-card space-y-4">
      <div className="flex items-center justify-between border-b border-border/40 pb-3">
        <div className="flex items-center gap-2">
          <Newspaper className="w-5 h-5 text-primary" />
          <h3 className="font-bold text-foreground text-base tracking-tight">
            Recent News & Press Releases
          </h3>
        </div>
        <span className="text-xs font-semibold text-muted-foreground px-2 py-0.5 rounded-full bg-secondary">
          {news.length} {news.length === 1 ? "article" : "articles"}
        </span>
      </div>

      {isLoading ? (
        <div className="space-y-3 py-2 animate-pulse">
          {[...Array(3)].map((_, idx) => (
            <div key={idx} className="h-16 bg-card/50 rounded-xl border border-border/30"></div>
          ))}
        </div>
      ) : news.length === 0 ? (
        <div className="py-8 text-center text-muted-foreground text-sm">
          No recent news articles found for this ticker.
        </div>
      ) : (
        <div className="divide-y divide-border/40">
          {news.map((article) => (
            <a
              key={article.id}
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="py-4 flex items-start justify-between gap-4 group hover:bg-secondary/30 px-3 -mx-3 rounded-xl transition-all"
            >
              <div className="space-y-1.5 flex-1">
                <h4 className="font-semibold text-foreground text-sm group-hover:text-primary transition-colors leading-snug">
                  {article.title}
                </h4>
                <div className="flex items-center gap-3 text-xs text-muted-foreground">
                  <span className="font-bold text-foreground/80">{article.source}</span>
                  {article.published_at && (
                    <span className="flex items-center gap-1">
                      <Calendar className="w-3 h-3" />
                      <span>{new Date(article.published_at).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit" })}</span>
                    </span>
                  )}
                </div>
              </div>
              <div className="self-center p-2 rounded-lg bg-secondary/50 text-muted-foreground group-hover:text-primary group-hover:bg-primary/10 transition-all shrink-0">
                <ExternalLink className="w-4 h-4" />
              </div>
            </a>
          ))}
        </div>
      )}
    </div>
  );
};

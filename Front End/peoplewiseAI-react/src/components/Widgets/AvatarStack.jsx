import { memo } from "react";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";

/**
 * AvatarStack
 * Overlapping avatars with a "+N" overflow badge. Great for assignees/participants chips.
 *
 * Props
 * - people: Array<{ id?: string|number, name: string, src?: string }>
 * - max: number – Max avatars to show before overflow (default 5)
 * - size: "xs" | "sm" | "md" | "lg" (default "sm")
 * - className: string – Extra classes
 */

const SIZE = {
    xs: { img: "h-6 w-6", text: "text-[10px]", ring: "ring-1" },
    sm: { img: "h-8 w-8", text: "text-[11px]", ring: "ring-2" },
    md: { img: "h-10 w-10", text: "text-xs", ring: "ring-2" },
    lg: { img: "h-12 w-12", text: "text-sm", ring: "ring-2" },
};

function initials(name = "?") {
    const parts = String(name).trim().split(/\s+/);
    const first = parts[0]?.[0] ?? "?";
    const last = parts.length > 1 ? parts[parts.length - 1][0] ?? "" : "";
    return (first + last).toUpperCase();
}

function Avatar({ person, size = "sm" }) {
    const s = SIZE[size] ?? SIZE.sm;
    if (person?.src) {
        return (
            <img
                src={person.src}
                alt={person.name}
                className={`${s.img} rounded-full object-cover ${s.ring} ring-background outline outline-1 -outline-offset-1 outline-border`}
                loading="lazy"
            />
        );
    }
    return (
        <div
            className={`${s.img} grid place-items-center rounded-full bg-muted ${s.ring} ring-background outline outline-1 -outline-offset-1 outline-border`}
            aria-label={person?.name}
        >
            <span className={`font-medium text-foreground/80 ${s.text}`}>{initials(person?.name)}</span>
        </div>
    );
}

function AvatarStackBase({ people = [], max = 5, size = "sm", className = "" }) {
    const shown = people.slice(0, Math.max(0, max));
    const overflow = Math.max(0, people.length - shown.length);

    return (
        <TooltipProvider>
            <div className={`flex items-center -space-x-2 ${className}`}>
                {shown.map((p, idx) => (
                    <Tooltip key={p?.id ?? `${p?.name}-${idx}`}>
                        <TooltipTrigger asChild>
                            <div className="inline-block select-none">
                                <Avatar person={p} size={size} />
                            </div>
                        </TooltipTrigger>
                        <TooltipContent>{p?.name}</TooltipContent>
                    </Tooltip>
                ))}
                {overflow > 0 && (
                    <div
                        className={`${SIZE[size]?.img ?? SIZE.sm.img} grid place-items-center rounded-full bg-muted ${SIZE[size]?.ring ?? SIZE.sm.ring} ring-background outline outline-1 -outline-offset-1 outline-border`}
                        aria-label={`${overflow} more`}
                        title={`${overflow} more`}
                    >
                        <span className={`${SIZE[size]?.text ?? SIZE.sm.text} font-medium text-muted-foreground`}>+{overflow}</span>
                    </div>
                )}
            </div>
        </TooltipProvider>
    );
}

export default memo(AvatarStackBase);

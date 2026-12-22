# Reactive behaviour tree - 3050

Priority Fallback/Sequence tree (battery > obstacle > blocked/replan
> dock > drive) ticked at 10 Hz, versus a latched controller that
finishes its current action before re-checking conditions. Five
scripted scenarios, independent checker recounts the tick traces.
Pure stdlib, no installs. See PREDICTION.md for bars and fence.

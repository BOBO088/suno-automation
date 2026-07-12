# User Prompt Template - Suno MV Storyboard

Generate a storyboard JSON for the following song.

## Song Info
- **Name**: {{song_name}}
- **Aspect**: {{aspect}}
- **Visual Style Hint**: {{visual_style_hint}}  (if blank, infer from style_prompt + lyrics mood)

## Style Prompt (from Suno)
```
{{style_prompt}}
```

## Brief (创作简报)
```
{{brief}}
```

## Lyrics (preserve structure tags)
```
{{lyrics}}
```

## Output Requirements

1. Output ONLY the JSON object. No markdown fences, no commentary.
2. Match the schema in storyboard_system.md exactly.
3. Cover every lyric line in order.
4. Image prompts in English, cinematic, ≤60 words.
5. Pick 3-5 key images per section that recur across the song.
6. Make the visual world feel coherent and evolving, not random.

Generate now.

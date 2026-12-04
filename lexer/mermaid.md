# AFD-ul lexerului C99 (`main.py`)

Graful corespunde funcției `C99Lexer._step`. Stările finale (cele din `FINAL_TO_TOKEN_TYPE`) au cerc dublu.
Orice caracter fără tranziție explicită blochează automatul (`None`); lexerul întoarce apoi
tokenul ultimei stări finale atinse (cea mai lungă potrivire).

```mermaid
flowchart LR
    START((START))

    %% ===== stari finale =====
    F_IDENT(((F_IDENT)))
    F_INT(((F_INT)))
    F_FLOAT(((F_FLOAT)))
    F_CHAR(((F_CHAR)))
    F_STRING(((F_STRING)))
    F_OP(((F_OP)))
    F_PUNCT(((F_PUNCT)))
    F_SKIP(((F_SKIP)))
    S_ZERO(((S_ZERO)))
    F_HEX(((F_HEX)))
    F_INT_SUF(((F_INT_SUF)))
    F_FLOAT_EXP(((F_FLOAT_EXP)))
    F_FLOAT_SUF(((F_FLOAT_SUF)))
    S_DOT(((S_DOT)))
    S_SLASH(((S_SLASH)))
    S_PLUS(((S_PLUS)))
    S_MINUS(((S_MINUS)))
    S_AMP(((S_AMP)))
    S_PIPE(((S_PIPE)))
    S_LT(((S_LT)))
    S_SHL(((S_SHL)))
    S_GT(((S_GT)))
    S_SHR(((S_SHR)))
    S_EQ_ONE(((S_EQ_ONE)))

    %% ===== stari nefinale =====
    S_DOT2((S_DOT2))
    S_HEX_X((S_HEX_X))
    S_EXP((S_EXP))
    S_EXP_SIGN((S_EXP_SIGN))
    S_STR((S_STR))
    S_STR_ESC((S_STR_ESC))
    S_CHAR((S_CHAR))
    S_CHAR_ESC((S_CHAR_ESC))
    S_LINE_CMT((S_LINE_CMT))
    S_BLK_CMT((S_BLK_CMT))
    S_BLK_STAR((S_BLK_STAR))

    %% ===== din START =====
    START -->|"spatiu, tab, CR, newline"| F_SKIP
    START -->|"litera, _"| F_IDENT
    START -->|"0"| S_ZERO
    START -->|"1-9"| F_INT
    START -->|"."| S_DOT
    START -->|"#quot;"| S_STR
    START -->|"'"| S_CHAR
    START -->|"/"| S_SLASH
    START -->|"+"| S_PLUS
    START -->|"-"| S_MINUS
    START -->|"#amp;"| S_AMP
    START -->|"#124;"| S_PIPE
    START -->|"#lt;"| S_LT
    START -->|"#gt;"| S_GT
    START -->|"= ! * % ^"| S_EQ_ONE
    START -->|"~"| F_OP
    START -->|"; ( ) { } [ ] #35; , : ?"| F_PUNCT

    %% ===== identificatori =====
    F_IDENT -->|"litera, cifra, _"| F_IDENT

    %% ===== constante intregi / hexa =====
    S_ZERO -->|"x, X"| S_HEX_X
    S_ZERO -->|"0-9"| F_INT
    S_ZERO -->|"."| F_FLOAT
    S_ZERO -->|"e, E"| S_EXP
    S_ZERO -->|"u U l L"| F_INT_SUF
    S_HEX_X -->|"0-9 a-f A-F"| F_HEX
    F_HEX -->|"0-9 a-f A-F"| F_HEX
    F_HEX -->|"u U l L"| F_INT_SUF
    F_INT_SUF -->|"u U l L"| F_INT_SUF
    F_INT -->|"0-9"| F_INT
    F_INT -->|"."| F_FLOAT
    F_INT -->|"e, E"| S_EXP
    F_INT -->|"u U l L"| F_INT_SUF

    %% ===== constante flotante =====
    S_DOT -->|"0-9"| F_FLOAT
    S_DOT -->|"."| S_DOT2
    S_DOT2 -->|"."| F_PUNCT
    F_FLOAT -->|"0-9"| F_FLOAT
    F_FLOAT -->|"e, E"| S_EXP
    F_FLOAT -->|"f F l L"| F_FLOAT_SUF
    S_EXP -->|"+ -"| S_EXP_SIGN
    S_EXP -->|"0-9"| F_FLOAT_EXP
    S_EXP_SIGN -->|"0-9"| F_FLOAT_EXP
    F_FLOAT_EXP -->|"0-9"| F_FLOAT_EXP
    F_FLOAT_EXP -->|"f F l L"| F_FLOAT_SUF

    %% ===== siruri =====
    S_STR -->|"#92;"| S_STR_ESC
    S_STR -->|"#quot;"| F_STRING
    S_STR -->|"altceva (nu newline)"| S_STR
    S_STR_ESC -->|"orice (nu newline)"| S_STR

    %% ===== caractere =====
    S_CHAR -->|"#92;"| S_CHAR_ESC
    S_CHAR -->|"'"| F_CHAR
    S_CHAR -->|"altceva (nu newline)"| S_CHAR
    S_CHAR_ESC -->|"orice (nu newline)"| S_CHAR

    %% ===== spatii si comentarii =====
    F_SKIP -->|"spatiu, tab, CR, newline"| F_SKIP
    S_SLASH -->|"/"| S_LINE_CMT
    S_SLASH -->|"*"| S_BLK_CMT
    S_SLASH -->|"="| F_OP
    S_LINE_CMT -->|"newline"| F_SKIP
    S_LINE_CMT -->|"altceva"| S_LINE_CMT
    S_BLK_CMT -->|"*"| S_BLK_STAR
    S_BLK_CMT -->|"altceva"| S_BLK_CMT
    S_BLK_STAR -->|"/"| F_SKIP
    S_BLK_STAR -->|"*"| S_BLK_STAR
    S_BLK_STAR -->|"altceva"| S_BLK_CMT

    %% ===== operatori =====
    S_PLUS -->|"+ ="| F_OP
    S_MINUS -->|"- = #gt;"| F_OP
    S_AMP -->|"#amp; ="| F_OP
    S_PIPE -->|"#124; ="| F_OP
    S_LT -->|"="| F_OP
    S_LT -->|"#lt;"| S_SHL
    S_SHL -->|"="| F_OP
    S_GT -->|"="| F_OP
    S_GT -->|"#gt;"| S_SHR
    S_SHR -->|"="| F_OP
    S_EQ_ONE -->|"="| F_OP

    classDef final fill:#d4f7d4,stroke:#2e7d32,stroke-width:2px
    classDef nonfinal fill:#fff3cd,stroke:#b8860b
    classDef start fill:#cfe2ff,stroke:#0d47a1,stroke-width:2px
    class F_IDENT,F_INT,F_FLOAT,F_CHAR,F_STRING,F_OP,F_PUNCT,F_SKIP,S_ZERO,F_HEX,F_INT_SUF,F_FLOAT_EXP,F_FLOAT_SUF,S_DOT,S_SLASH,S_PLUS,S_MINUS,S_AMP,S_PIPE,S_LT,S_SHL,S_GT,S_SHR,S_EQ_ONE final
    class S_DOT2,S_HEX_X,S_EXP,S_EXP_SIGN,S_STR,S_STR_ESC,S_CHAR,S_CHAR_ESC,S_LINE_CMT,S_BLK_CMT,S_BLK_STAR nonfinal
    class START start
```

## Stări finale → tip token

| Stare | Token |
|---|---|
| `F_IDENT` | identificator / cuvânt cheie (decis în `_finalise_token`) |
| `F_INT`, `S_ZERO`, `F_HEX`, `F_INT_SUF` | constantă întreagă |
| `F_FLOAT`, `F_FLOAT_EXP`, `F_FLOAT_SUF` | constantă flotantă |
| `F_CHAR` | constantă caracter |
| `F_STRING` | constantă șir |
| `F_OP`, `S_DOT`, `S_SLASH`, `S_PLUS`, `S_MINUS`, `S_AMP`, `S_PIPE`, `S_LT`, `S_SHL`, `S_GT`, `S_SHR`, `S_EQ_ONE` | operator |
| `F_PUNCT` | separator (inclusiv `...`) |
| `F_SKIP` | ignorat (spații, comentarii) |

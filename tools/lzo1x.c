/* LZO1X blocks, read and written (the game's packages are made of them): our own code, written from the format's
   description. The two functions have liblzo2's names and arguments, so tools/upkdecomp.py and upkpatch.py can use
   either. Built as a shared library for the download; a build from source uses the system's liblzo2.
   Public domain (the Unlicense), as the rest of this repository. */
#include <stdint.h>
#include <string.h>

typedef unsigned char u8;
enum { OK = 0, BAD_INPUT = -4, NO_ROOM = -5, BAD_MATCH = -6, LEFT_OVER = -8 };

/* a length too big for its field: 255 for every zero byte, then the last byte; 0 on a cut input */
static size_t long_length(const u8 **ip, const u8 *end, size_t base)
{
    while (*ip < end && !**ip) {
        base += 255;
        (*ip)++;
    }
    return *ip < end ? base + *(*ip)++ : 0;
}

int lzo1x_decompress_safe(const u8 *in, unsigned long in_len, u8 *out, unsigned long *out_len, void *unused)
{
    const u8 *ip = in, *ie = in + in_len;
    u8 *op = out, *oe = out + *out_len;
    size_t lits = 0, len, dist;
    unsigned state = 0;                         /* literals the last instruction copied: 0, 1-3, or 4 for a run */
    (void)unused;
    *out_len = 0;
    if (ip < ie && *ip > 17) {
        lits = *ip++ - 17u;
        state = lits < 4 ? (unsigned)lits : 4;
        goto literals;
    }
    for (;;) {
        if (ip >= ie)
            return BAD_INPUT;
        unsigned t = *ip++, tail;
        if (t < 16 && state == 0) {             /* a run of literals */
            lits = t ? t + 3u : long_length(&ip, ie, 18);
            if (!lits)
                return BAD_INPUT;
            state = 4;
            goto literals;
        }
        if (t < 16 || t >= 64) {                /* a match with one more byte */
            if (ip >= ie)
                return BAD_INPUT;
            unsigned h = *ip++;
            tail = t & 3;
            if (t >= 64) {
                len = t >= 128 ? 5 + (t >> 5 & 3) : 3 + (t >> 5 & 1);
                dist = (h << 3) + (t >> 2 & 7) + 1;
            } else {
                len = state == 4 ? 3 : 2;
                dist = (h << 2) + (t >> 2) + (state == 4 ? 2049 : 1);
            }
        } else {                                /* one with a length and two bytes */
            unsigned mask = t >= 32 ? 31 : 7;
            len = t & mask ? (t & mask) + 2 : long_length(&ip, ie, mask + 2);
            if (!len || ie - ip < 2)
                return BAD_INPUT;
            unsigned d = ip[0] | (unsigned)ip[1] << 8;
            ip += 2;
            tail = d & 3;
            dist = (d >> 2) + 1;
            if (t < 32) {
                dist += 16383 + ((t & 8) << 11);
                if (dist == 16384) {            /* the end */
                    *out_len = (unsigned long)(op - out);
                    return ip == ie ? OK : LEFT_OVER;
                }
            }
        }
        if (dist > (size_t)(op - out))
            return BAD_MATCH;
        if (len > (size_t)(oe - op))
            return NO_ROOM;
        for (const u8 *m = op - dist; len; len--)
            *op++ = *m++;                       /* (byte by byte: a match may overlap what it makes) */
        lits = state = tail;
    literals:
        if (lits > (size_t)(ie - ip))
            return BAD_INPUT;
        if (lits > (size_t)(oe - op))
            return NO_ROOM;
        memcpy(op, ip, lits);
        op += lits;
        ip += lits;
    }
}

static u8 *put_long(u8 *op, size_t n)           /* n >= 1 */
{
    while (n > 255) {
        *op++ = 0;
        n -= 255;
    }
    *op++ = (u8)n;
    return op;
}

/* literals before a match (or the end): up to three go in the last match's two spare bits */
static u8 *put_literals(u8 *op, const u8 *lit, size_t n, u8 *spare)
{
    if (!spare && n && n <= 238)
        *op++ = (u8)(17 + n);
    else if (n && n < 4)
        *spare |= (u8)n;
    else if (n && n <= 18)
        *op++ = (u8)(n - 3);
    else if (n) {
        *op++ = 0;
        op = put_long(op, n - 18);
    }
    memcpy(op, lit, n);
    return op + n;
}

/* OUT needs LEN + LEN / 16 + 67 bytes, WORK 65536 */
int lzo1x_1_compress(const u8 *in, unsigned long len, u8 *out, unsigned long *out_len, void *work)
{
    uint32_t *seen = work;                      /* 16384 places + 1, by the hash of four bytes */
    const u8 *ip = in, *lit = in, *end = in + len;
    u8 *op = out, *spare = NULL;
    memset(seen, 0, 16384 * sizeof *seen);
    while (end - ip > 4) {
        uint32_t v;
        memcpy(&v, ip, 4);
        uint32_t *slot = &seen[v * 2654435761u >> 18];
        const u8 *m = *slot ? in + *slot - 1 : NULL;
        *slot = (uint32_t)(ip - in) + 1;
        if (!m || ip - m >= 49152 || memcmp(m, ip, 4)) {
            ip += 1 + ((ip - lit) >> 5);        /* (faster over what doesn't compress) */
            continue;
        }
        size_t n = 4, dist = (size_t)(ip - m);
        while (ip + n < end && m[n] == ip[n])
            n++;
        op = put_literals(op, lit, (size_t)(ip - lit), spare);
        if (n <= 8 && dist <= 2048) {
            unsigned d = (unsigned)dist - 1;
            spare = op;
            *op++ = (u8)(((n - 1) << 5) | (d & 7) << 2);
            *op++ = (u8)(d >> 3);
        } else {
            unsigned far = dist > 16384, max = far ? 9 : 33, d = (unsigned)dist - (far ? 16384 : 1);
            u8 first = (u8)(far ? 16 | (d >> 14 & 1) << 3 : 32);
            if (n <= max)
                *op++ = (u8)(first | (n - 2));
            else {
                *op++ = first;
                op = put_long(op, n - max);
            }
            d &= 16383;
            spare = op;
            *op++ = (u8)(d << 2);
            *op++ = (u8)(d >> 6);
        }
        ip += n;
        lit = ip;
    }
    op = put_literals(op, lit, (size_t)(end - lit), spare);
    *op++ = 17;
    *op++ = 0;
    *op++ = 0;
    *out_len = (unsigned long)(op - out);
    return OK;
}

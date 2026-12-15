/* Task 096: the parts of Task 095's solver that take the time with 19 or 37 silks a yarn, in C. The arithmetic is Task
   095's (`free.Free._piece`, `free.windings`) and Task 076's (`crossing.closest_points`), line for line; `check.py`
   compares the two. Built by `fast.py`. */
#include <math.h>
#include <stdint.h>

static inline double clip01(double v) { return v < 0.0 ? 0.0 : (v > 1.0 ? 1.0 : v); }

/* Pairs lo..hi-1 of the list. q: (Q, 3). sa, sb: the two ends of each segment (both sections). half, mid: each segment's.
   g (Q, 3) is added to; force[k] is written (0 where none). Returns the energy; *low: the least distance seen. */
double contacts(const double *q, const int32_t *sa, const int32_t *sb, const double *half, const double *mid,
                const int32_t *pi, const int32_t *pj, const double *lam, int64_t lo, int64_t hi,
                double dia, double mu, double extra, double *g, double *force, double *low) {
    double val = 0.0, least = INFINITY;
    for (int64_t k = lo; k < hi; k++) {
        const int32_t i = pi[k], j = pj[k];
        const double *mi = mid + 3 * i, *mj = mid + 3 * j;
        const double gx = mi[0] - mj[0], gy = mi[1] - mj[1], gz = mi[2] - mj[2];
        const double reach = dia + half[i] + half[j] + extra + 1e-9;
        force[k] = 0.0;
        if (gx * gx + gy * gy + gz * gz >= reach * reach) continue;
        const int32_t ia = 3 * sa[i], ib = 3 * sb[i], ja = 3 * sa[j], jb = 3 * sb[j];
        double d1[3], d2[3], r[3], a = 0, e = 0, f = 0, c = 0, bb = 0;
        for (int m = 0; m < 3; m++) {
            d1[m] = q[ib + m] - q[ia + m];
            d2[m] = q[jb + m] - q[ja + m];
            r[m] = q[ia + m] - q[ja + m];
            a += d1[m] * d1[m]; e += d2[m] * d2[m]; f += d2[m] * r[m]; c += d1[m] * r[m]; bb += d1[m] * d2[m];
        }
        const double denom = a * e - bb * bb;
        double s;
        if (denom <= 1e-10 * a * e) {
            const double s0 = -c / a, s1 = (bb - c) / a;
            s = 0.5 * (clip01(s0 < s1 ? s0 : s1) + clip01(s0 < s1 ? s1 : s0));
        } else {
            s = clip01((bb * f - c * e) / denom);
        }
        double t = (bb * s + f) / e;
        const double tc = clip01(t);
        if (t != tc) s = clip01((bb * tc - c) / a);
        t = tc;
        double v[3], d = 0;
        for (int m = 0; m < 3; m++) {
            v[m] = (q[ia + m] + s * d1[m]) - (q[ja + m] + t * d2[m]);
            d += v[m] * v[m];
        }
        d = sqrt(d);
        if (d < least) least = d;
        const double fo = lam[k] + mu * (dia - d);
        if (fo <= 0.0) continue;
        force[k] = fo;
        val += fo * fo;
        const double w = fo / (d > 1e-12 ? d : 1e-12);
        for (int m = 0; m < 3; m++) {
            const double u = v[m] * w;
            g[ia + m] -= (1.0 - s) * u;
            g[ib + m] -= s * u;
            g[ja + m] += (1.0 - t) * u;
            g[jb + m] += t * u;
        }
    }
    *low = least;
    return val / (2.0 * mu);
}

/* Pieces (monotone in x, increasing): nodes p (M, 3), piece k is p[off[k]] .. p[off[k + 1] - 1], on silk owner[k], run
   through in the sense sign[k]. For piece k in lo..hi-1 and every later piece: the turns of the line between them over the
   x they share within x0..x1, added to out (F, F). */
void windings(const double *p, const int64_t *off, const int64_t *owner, const double *sign, int64_t pieces,
              double x0, double x1, int64_t silks, int64_t lo, int64_t hi, double *out) {
    for (int64_t k = lo; k < hi; k++) {
        for (int64_t l = k + 1; l < pieces; l++) {
            const double *a = p + 3 * off[k], *b = p + 3 * off[l];
            const int64_t na = off[k + 1] - off[k], nb = off[l + 1] - off[l];
            double from = a[0] > b[0] ? a[0] : b[0], to = a[3 * (na - 1)] < b[3 * (nb - 1)] ? a[3 * (na - 1)] : b[3 * (nb - 1)];
            if (from < x0) from = x0;
            if (to > x1) to = x1;
            if (to <= from) continue;
            int64_t i = 0, j = 0;
            while (i < na - 2 && a[3 * (i + 1)] <= from) i++;
            while (j < nb - 2 && b[3 * (j + 1)] <= from) j++;
            double x = from, sum = 0.0, uy = 0, uz = 0;
            int begun = 0;
            for (;;) {
                const double *a0 = a + 3 * i, *a1 = a0 + 3, *b0 = b + 3 * j, *b1 = b0 + 3;
                const double wa = a1[0] > a0[0] ? (x - a0[0]) / (a1[0] - a0[0]) : 0.0;
                const double wb = b1[0] > b0[0] ? (x - b0[0]) / (b1[0] - b0[0]) : 0.0;
                const double ry = (b0[1] + wb * (b1[1] - b0[1])) - (a0[1] + wa * (a1[1] - a0[1]));
                const double rz = (b0[2] + wb * (b1[2] - b0[2])) - (a0[2] + wa * (a1[2] - a0[2]));
                if (begun) sum += atan2(uy * rz - uz * ry, uy * ry + uz * rz);
                begun = 1;
                uy = ry; uz = rz;
                if (x >= to) break;
                while (i < na - 2 && a[3 * (i + 1)] <= x) i++;
                while (j < nb - 2 && b[3 * (j + 1)] <= x) j++;
                double next = to;
                if (a[3 * (i + 1)] > x && a[3 * (i + 1)] < next) next = a[3 * (i + 1)];
                if (b[3 * (j + 1)] > x && b[3 * (j + 1)] < next) next = b[3 * (j + 1)];
                x = next;
            }
            sum *= sign[k] * sign[l] / (2.0 * M_PI);
            out[owner[k] * silks + owner[l]] += sum;
            out[owner[l] * silks + owner[k]] += sum;
        }
    }
}

/* The two loops of L-BFGS: d (n) comes in as -g and goes out as the direction. S, Y: (cap, n) rings, the m latest pairs
   end at row last. */
void two_loops(double *d, const double *S, const double *Y, const double *rho, int64_t cap, int64_t last, int64_t m, int64_t n) {
    double al[256];
    for (int64_t h = 0; h < m; h++) {
        const int64_t k = (last - h + cap) % cap;
        const double *s = S + k * n, *y = Y + k * n;
        double a = 0.0;
        for (int64_t i = 0; i < n; i++) a += s[i] * d[i];
        a *= rho[k];
        al[h] = a;
        for (int64_t i = 0; i < n; i++) d[i] -= a * y[i];
    }
    if (m) {
        const double *y = Y + last * n;
        double yy = 0.0;
        for (int64_t i = 0; i < n; i++) yy += y[i] * y[i];
        yy = 1.0 / (rho[last] * yy);
        for (int64_t i = 0; i < n; i++) d[i] *= yy;
    }
    for (int64_t h = m - 1; h >= 0; h--) {
        const int64_t k = (last - h + cap) % cap;
        const double *s = S + k * n, *y = Y + k * n;
        double b = 0.0;
        for (int64_t i = 0; i < n; i++) b += y[i] * d[i];
        b = al[h] - rho[k] * b;
        for (int64_t i = 0; i < n; i++) d[i] += b * s[i];
    }
}

/* Task 093's `relief`: balls of radius r about the points p (M, 3) (along, across, height), on silks who: the highest at each
   place of an (nx, ny) grid of `cell` from (x0, y0). high starts at -inf, silk at -1. */
void relief(const double *p, const int64_t *who, int64_t m, double r, double cell, double x0, double y0, int64_t nx, int64_t ny,
            double *high, int64_t *silk) {
    const int64_t k = (int64_t)ceil(r / cell);
    for (int64_t a = 0; a < m; a++) {
        const double x = p[3 * a], y = p[3 * a + 1], z = p[3 * a + 2];
        const int64_t i0 = (int64_t)rint((x - x0) / cell), j0 = (int64_t)rint((y - y0) / cell);
        for (int64_t i = i0 - k < 0 ? 0 : i0 - k; i <= i0 + k && i < nx; i++) {
            const double dx = x0 + i * cell - x;
            for (int64_t j = j0 - k < 0 ? 0 : j0 - k; j <= j0 + k && j < ny; j++) {
                const double dy = y0 + j * cell - y, h2 = r * r - dx * dx - dy * dy;
                if (h2 <= 0.0) continue;
                const double h = z + sqrt(h2);
                if (h > high[i * ny + j]) { high[i * ny + j] = h; silk[i * ny + j] = who[a]; }
            }
        }
    }
}

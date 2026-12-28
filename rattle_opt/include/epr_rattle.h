#ifndef EPR_RATTLE_H
#define EPR_RATTLE_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/*
 * Preconditions:
 * - tags_ptr non-NULL when tags_len > 0.
 * Returns first index i < tags_len with tags_ptr[i] == target, else tags_len.
 */
size_t epr_rattle_find_first_base(const uint32_t *tags_ptr, size_t tags_len, uint32_t target);
size_t epr_rattle_find_first_opt(const uint32_t *tags_ptr, size_t tags_len, uint32_t target);

/*
 * Preconditions:
 * - tags_ptr non-NULL when tags_len > 0.
 * - out_ptr non-NULL with out_len >= 4, non-aliasing with tags_ptr.
 * Writes [begin_idx, end_idx, info_idx, info_count] to out_ptr[0..4].
 * Returns status: 0=missing begin/end, 1=multiple info, 2=missing info, 3=valid info.
 */
uint32_t epr_rattle_parse_doc_markers_base(
    const uint32_t *tags_ptr, size_t tags_len,
    uint32_t begin_tag, uint32_t end_tag, uint32_t info_tag,
    size_t *out_ptr, size_t out_len);
uint32_t epr_rattle_parse_doc_markers_opt(
    const uint32_t *tags_ptr, size_t tags_len,
    uint32_t begin_tag, uint32_t end_tag, uint32_t info_tag,
    size_t *out_ptr, size_t out_len);

/*
 * Preconditions:
 * - 1 <= pat_len <= lines_len; lines_ptr and pat_ptr non-NULL.
 * Returns first start index i <= lines_len - pat_len matching pat, else lines_len.
 */
size_t epr_rattle_find_source_window_base(
    const uint32_t *lines_ptr, size_t lines_len,
    const uint32_t *pat_ptr, size_t pat_len);
size_t epr_rattle_find_source_window_opt(
    const uint32_t *lines_ptr, size_t lines_len,
    const uint32_t *pat_ptr, size_t pat_len);

#ifdef __cplusplus
}
#endif

#endif /* EPR_RATTLE_H */

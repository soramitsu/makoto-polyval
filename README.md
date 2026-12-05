# Makoto POLYVAL

This Kamotsu library implements POLYVAL over GF(2¹²⁸) in pure Makoto. It accepts 16-byte little-endian keys and blocks. Each update computes the RFC 8452 dot product in 128 fixed iterations with 64-bit shifts and XORs. Key and block bits select masks. The implementation uses no I/O capabilities. [RFC 8452 section 3](https://www.rfc-editor.org/rfc/rfc8452.html#section-3)

Initialize a zero accumulator with `polyval::new(&key)`. Absorb a full block with `polyval::update(&mut state, &block)`. For each independent byte segment, `polyval::update_padded` absorbs all full blocks and pads the last partial block with zeros. `polyval::update_padded_range` takes a half-open range and returns false before modifying the state when the range is invalid. `polyval::finalize(&state)` reads the current 16-byte value and permits further updates.

`polyval::mul_x(&element)` multiplies a little-endian field element by x. GHASH can convert its reversed hash key with this operation and reverse each input block and the resulting digest. The field-doubling test includes the corrected Appendix A value. [RFC 8452 Appendix A and verified errata](https://www.rfc-editor.org/rfc/inline-errata/rfc8452.html)

## Verification

```sh
kamotsu --package conformance test --native
python3 conformance/compare.py
```

With the Cargo dependencies cached, the differential checks 384 hash results and 384 field doublings against the locked RustCrypto `polyval 0.7.3` on the checked native backend and reference interpreter. The inputs exercise all key and block bit positions and independent segments from zero to 65 bytes.

Licensed under Apache-2.0.

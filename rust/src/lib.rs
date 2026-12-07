#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']'".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':'".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}'".to_string()),
                }
            }
        }
    }
}

fn round4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

pub mod entropy_profiler {
    use std::collections::BTreeMap;

    use super::round4;
    use crate::json::JsonValue;

    pub fn handle_score_meeting_entropy(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let meetings = payload
            .get("meetings")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'meetings' array".to_string())?;

        let mut total_burn: f64 = 0.0;
        let mut total_entropy: f64 = 0.0;
        let mut max_channels: i64 = 0;
        let mut critical_meetings: Vec<JsonValue> = Vec::new();
        let mut results: Vec<JsonValue> = Vec::with_capacity(meetings.len());

        for (idx, item) in meetings.iter().enumerate() {
            let obj = item
                .as_object()
                .ok_or_else(|| format!("Meeting at index {idx} must be an object"))?;
            let mid = obj
                .get("meeting_id")
                .and_then(|v| v.as_str())
                .map(|s| s.trim().to_string())
                .filter(|s| !s.is_empty())
                .unwrap_or_else(|| format!("mtg-{idx}"));

            let n = match obj.get("attendees") {
                Some(JsonValue::Array(arr)) => arr.len() as i64,
                Some(v) => v.as_i64().unwrap_or(1),
                None => 1,
            }
            .max(0);

            let duration_min = obj
                .get("duration_minutes")
                .and_then(|v| v.as_f64())
                .unwrap_or(60.0)
                .max(0.0);
            let rate = obj
                .get("hourly_rate_usd")
                .and_then(|v| v.as_f64())
                .unwrap_or(125.0)
                .max(0.0);
            let has_agenda = obj.get("has_agenda").and_then(|v| v.as_bool()).unwrap_or(false);
            let has_owner = obj.get("has_owner").and_then(|v| v.as_bool()).unwrap_or(false);

            let shannon = if let Some(shares) = obj.get("topic_shares").and_then(|v| v.as_array()) {
                let vals: Vec<f64> = shares
                    .iter()
                    .filter_map(|x| x.as_f64())
                    .filter(|&x| x > 0.0)
                    .collect();
                let sum: f64 = vals.iter().sum();
                if sum > 0.0 {
                    vals.iter()
                        .map(|&v| {
                            let p = v / sum;
                            -p * p.log2()
                        })
                        .sum()
                } else if !has_agenda {
                    (n.max(2) as f64).log2()
                } else {
                    1.0
                }
            } else if !has_agenda {
                (n.max(2) as f64).log2()
            } else {
                1.0
            };

            let brooks = if n > 1 { n * (n - 1) / 2 } else { 0 };
            if brooks > max_channels {
                max_channels = brooks;
            }
            let burn_usd = round4((n as f64) * (duration_min / 60.0) * rate);
            let penalty = (if !has_agenda { 25.0 } else { 0.0 })
                + (if !has_owner { 20.0 } else { 0.0 })
                + ((brooks as f64) * 0.5).min(30.0);
            let entropy_score = round4((shannon * 15.0 + penalty).min(100.0));
            let grade = if entropy_score >= 70.0 {
                critical_meetings.push(JsonValue::Str(mid.clone()));
                "critical"
            } else if entropy_score >= 45.0 {
                "high"
            } else {
                "healthy"
            };

            total_burn += burn_usd;
            total_entropy += entropy_score;

            let mut entry = BTreeMap::new();
            entry.insert("meeting_id".to_string(), JsonValue::Str(mid));
            entry.insert("attendees".to_string(), JsonValue::Int(n));
            entry.insert("brooks_channels".to_string(), JsonValue::Int(brooks));
            entry.insert("burn_usd".to_string(), JsonValue::Float(burn_usd));
            entry.insert("shannon_entropy".to_string(), JsonValue::Float(round4(shannon)));
            entry.insert("entropy_score".to_string(), JsonValue::Float(entropy_score));
            entry.insert("grade".to_string(), JsonValue::Str(grade.to_string()));
            results.push(JsonValue::Object(entry));
        }

        let count = meetings.len();
        let avg_entropy = if count == 0 {
            0.0
        } else {
            round4(total_entropy / count as f64)
        };
        let status = if avg_entropy >= 45.0 {
            "high_entropy"
        } else {
            "healthy"
        };

        let mut res = BTreeMap::new();
        res.insert("meeting_count".to_string(), JsonValue::Int(count as i64));
        res.insert("total_burn_usd".to_string(), JsonValue::Float(round4(total_burn)));
        res.insert("avg_entropy_score".to_string(), JsonValue::Float(avg_entropy));
        res.insert("max_brooks_channels".to_string(), JsonValue::Int(max_channels));
        res.insert("critical_meetings".to_string(), JsonValue::Array(critical_meetings));
        res.insert("results".to_string(), JsonValue::Array(results));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub mod blind_echo {
    use std::collections::BTreeMap;

    use super::round4;
    use crate::json::JsonValue;

    pub fn handle_aggregate_blind_echo(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let estimates = payload
            .get("estimates")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'estimates' array".to_string())?;
        let z_thresh = payload
            .get("minority_z_threshold")
            .and_then(|v| v.as_f64())
            .unwrap_or(1.2)
            .max(0.1);

        struct Est {
            value: f64,
            rationale: String,
        }

        let mut items: Vec<Est> = Vec::with_capacity(estimates.len());
        for (idx, raw) in estimates.iter().enumerate() {
            if let Some(obj) = raw.as_object() {
                let value = obj
                    .get("value")
                    .and_then(|v| v.as_f64())
                    .ok_or_else(|| format!("Estimate at index {idx} missing numeric 'value'"))?;
                let rationale = obj
                    .get("rationale")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                items.push(Est { value, rationale });
            } else if let Some(v) = raw.as_f64() {
                items.push(Est {
                    value: v,
                    rationale: String::new(),
                });
            } else {
                return Err(format!("Estimate at index {idx} must be number or object"));
            }
        }

        let n = items.len();
        if n == 0 {
            let mut res = BTreeMap::new();
            res.insert("count".to_string(), JsonValue::Int(0));
            res.insert("mean".to_string(), JsonValue::Float(0.0));
            res.insert("median".to_string(), JsonValue::Float(0.0));
            res.insert("std_dev".to_string(), JsonValue::Float(0.0));
            res.insert("dispersion_cv".to_string(), JsonValue::Float(0.0));
            res.insert("minority_count".to_string(), JsonValue::Int(0));
            res.insert("minority_views".to_string(), JsonValue::Array(Vec::new()));
            res.insert("anchoring_risk".to_string(), JsonValue::Str("low".to_string()));
            res.insert("status".to_string(), JsonValue::Str("empty".to_string()));
            return Ok(JsonValue::Object(res));
        }

        let sum: f64 = items.iter().map(|e| e.value).sum();
        let mean = sum / n as f64;
        let mut sorted: Vec<f64> = items.iter().map(|e| e.value).collect();
        sorted.sort_by(|a, b| a.total_cmp(b));
        let median = if n % 2 == 1 {
            sorted[n / 2]
        } else {
            (sorted[n / 2 - 1] + sorted[n / 2]) / 2.0
        };
        let var = items.iter().map(|e| (e.value - mean).powi(2)).sum::<f64>() / n as f64;
        let std_dev = var.sqrt();
        let cv = if mean.abs() > 1e-9 {
            round4(std_dev / mean.abs())
        } else {
            0.0
        };

        let mut minority_views: Vec<JsonValue> = Vec::new();
        if std_dev > 1e-9 {
            for e in &items {
                let z = (e.value - mean).abs() / std_dev;
                if z >= z_thresh {
                    let mut mv = BTreeMap::new();
                    mv.insert("value".to_string(), JsonValue::Float(round4(e.value)));
                    mv.insert("z_score".to_string(), JsonValue::Float(round4(z)));
                    mv.insert("rationale".to_string(), JsonValue::Str(e.rationale.clone()));
                    minority_views.push(JsonValue::Object(mv));
                }
            }
        }

        let anchoring_risk = if cv >= 0.4 {
            "high"
        } else if cv >= 0.2 {
            "moderate"
        } else {
            "low"
        };
        let status = if !minority_views.is_empty() {
            "minority_preserved"
        } else {
            "consensus"
        };

        let mut res = BTreeMap::new();
        res.insert("count".to_string(), JsonValue::Int(n as i64));
        res.insert("mean".to_string(), JsonValue::Float(round4(mean)));
        res.insert("median".to_string(), JsonValue::Float(round4(median)));
        res.insert("std_dev".to_string(), JsonValue::Float(round4(std_dev)));
        res.insert("dispersion_cv".to_string(), JsonValue::Float(cv));
        res.insert("minority_count".to_string(), JsonValue::Int(minority_views.len() as i64));
        res.insert("minority_views".to_string(), JsonValue::Array(minority_views));
        res.insert("anchoring_risk".to_string(), JsonValue::Str(anchoring_risk.to_string()));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub mod homeostasis_tracker {
    use std::collections::BTreeMap;

    use super::round4;
    use crate::json::JsonValue;

    pub fn handle_track_team_homeostasis(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let raw_pulses = payload
            .get("pulses")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'pulses' array".to_string())?;
        let alpha = payload
            .get("alpha")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.3)
            .clamp(0.01, 1.0);
        let cusum_thresh = payload
            .get("cusum_threshold")
            .and_then(|v| v.as_f64())
            .unwrap_or(3.0)
            .max(0.1);

        let mut pulses: Vec<f64> = Vec::with_capacity(raw_pulses.len());
        for (idx, item) in raw_pulses.iter().enumerate() {
            let v = item
                .as_f64()
                .ok_or_else(|| format!("Pulse at index {idx} must be a number"))?;
            pulses.push(v);
        }

        let target = payload
            .get("target")
            .and_then(|v| v.as_f64())
            .unwrap_or_else(|| {
                if pulses.is_empty() {
                    7.0
                } else {
                    let k = pulses.len().min(3);
                    pulses[..k].iter().sum::<f64>() / k as f64
                }
            });

        let mut ewma = target;
        let mut cusum_pos = 0.0_f64;
        let mut cusum_neg = 0.0_f64;
        let mut max_pos = 0.0_f64;
        let mut max_neg = 0.0_f64;
        let slack = 0.5_f64;
        let mut drift_events: Vec<JsonValue> = Vec::new();

        for (i, &x) in pulses.iter().enumerate() {
            ewma = alpha * x + (1.0 - alpha) * ewma;
            cusum_pos = (cusum_pos + (x - target - slack)).max(0.0);
            cusum_neg = (cusum_neg + (target - x - slack)).max(0.0);
            if cusum_pos > max_pos {
                max_pos = cusum_pos;
            }
            if cusum_neg > max_neg {
                max_neg = cusum_neg;
            }
            if cusum_pos >= cusum_thresh || cusum_neg >= cusum_thresh {
                let dir = if cusum_pos >= cusum_thresh { "up" } else { "down" };
                let mut ev = BTreeMap::new();
                ev.insert("index".to_string(), JsonValue::Int(i as i64));
                ev.insert("value".to_string(), JsonValue::Float(round4(x)));
                ev.insert("ewma".to_string(), JsonValue::Float(round4(ewma)));
                ev.insert("direction".to_string(), JsonValue::Str(dir.to_string()));
                drift_events.push(JsonValue::Object(ev));
            }
        }

        let drift_count = drift_events.len();
        let status = if drift_count > 0 {
            "drift_detected"
        } else {
            "homeostatic"
        };

        let mut res = BTreeMap::new();
        res.insert("sample_count".to_string(), JsonValue::Int(pulses.len() as i64));
        res.insert("target".to_string(), JsonValue::Float(round4(target)));
        res.insert("final_ewma".to_string(), JsonValue::Float(round4(ewma)));
        res.insert("max_cusum_pos".to_string(), JsonValue::Float(round4(max_pos)));
        res.insert("max_cusum_neg".to_string(), JsonValue::Float(round4(max_neg)));
        res.insert("drift_count".to_string(), JsonValue::Int(drift_count as i64));
        res.insert("drift_events".to_string(), JsonValue::Array(drift_events));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(map)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing string field 'op'");
    };
    let empty = BTreeMap::new();
    let payload = obj
        .get("payload")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);

    match op {
        "ping" => {
            let mut res = BTreeMap::new();
            res.insert(
                "worker".to_string(),
                JsonValue::Str("meeting-entropy-worker".to_string()),
            );
            res.insert(
                "version".to_string(),
                JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()),
            );
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "score_meeting_entropy" => {
            match entropy_profiler::handle_score_meeting_entropy(payload) {
                Ok(val) => ok_response(val),
                Err(e) => err_response(&e),
            }
        }
        "aggregate_blind_echo" => match blind_echo::handle_aggregate_blind_echo(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        "track_team_homeostasis" => {
            match homeostasis_tracker::handle_track_team_homeostasis(payload) {
                Ok(val) => ok_response(val),
                Err(e) => err_response(&e),
            }
        }
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_score_meeting_entropy() {
        let req = json::parse_json(
            r#"{"op":"score_meeting_entropy","payload":{"meetings":[{"meeting_id":"m1","attendees":8,"duration_minutes":60,"hourly_rate_usd":100,"has_agenda":false,"has_owner":false}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("max_brooks_channels").and_then(|v| v.as_i64()), Some(28));
        assert_eq!(res.get("status").and_then(|v| v.as_str()), Some("high_entropy"));
    }

    #[test]
    fn test_aggregate_blind_echo() {
        let req = json::parse_json(
            r#"{"op":"aggregate_blind_echo","payload":{"estimates":[{"value":5,"rationale":"normal"},{"value":5,"rationale":"normal"},{"value":5,"rationale":"normal"},{"value":5,"rationale":"normal"},{"value":30,"rationale":"legacy migration risk"}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("minority_count").and_then(|v| v.as_i64()), Some(1));
    }

    #[test]
    fn test_track_team_homeostasis() {
        let req = json::parse_json(
            r#"{"op":"track_team_homeostasis","payload":{"target":8.0,"pulses":[8.0,7.5,5.0,4.0,3.5],"cusum_threshold":3.0}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("status").and_then(|v| v.as_str()), Some("drift_detected"));
    }
}

use std::collections::HashMap;
use crate::eval::Node;

pub enum TokKind { Word, Num }
pub struct Token { pub kind: TokKind, pub text: String }

pub fn tokenize(input: &str) -> Vec<Token> {
    let mut out = Vec::new();
    let _m: HashMap<String, Node> = HashMap::new();
    for w in input.split_whitespace() { out.push(Token { kind: TokKind::Word, text: w.to_string() }); }
    out
}
fn helper_skip(s: &str) -> &str { s.trim() }

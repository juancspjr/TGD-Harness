use super::parser::TokKind;

pub struct Node { pub kind: TokKind }

impl Node {
    pub fn leaf() -> Self { Node { kind: TokKind::Word } }
}

macro_rules! mk_node { () => { Node { kind: TokKind::Num } } }

#[cfg(test)]
mod tests {
    #[test]
    fn it_counts() { assert_eq!(1 + 1, 2); }
}

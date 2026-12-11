package strkit

import (
	"strings"

	"example.com/strkit/strkit/internal/x"
)

const DefaultSep = "-"
var ErrEmpty = errEmpty{}

type StringKit struct{ Sep string }

type Transformer interface {
	Apply(string) string
}

func New(sep string) *StringKit { return &StringKit{Sep: sep} }

func (s *StringKit) Upper(v string) string { return strings.ToUpper(v) + x.Suffix }

func Join(parts []string) string { return strings.Join(parts, DefaultSep) }

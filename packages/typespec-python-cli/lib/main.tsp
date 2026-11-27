import "../dist/src/index.js";

using TypeSpec.Reflection;

namespace Cli;

scalar path extends string;
scalar glob extends string;
scalar regex extends string;

extern dec command(target: Model, name: valueof string);
extern dec forms(target: Model, ...forms: unknown[]);
extern dec form(target: Model);
extern dec note(target: Model, text: valueof string);
extern dec order(target: Model, kind: valueof string);
extern dec section(target: Model, name: valueof string);
extern dec exclusive(target: Model, group: valueof string);
extern dec requires(target: Model, property: ModelProperty);
extern dec operators(target: Model, operators: Enum);
extern dec token(target: Model, template: valueof string);
extern dec tuple(target: Model);

extern dec short(target: ModelProperty, ...names: valueof string[]);
extern dec long(target: ModelProperty, ...names: valueof string[]);
extern dec word(target: ModelProperty | EnumMember, ...names: valueof string[]);
extern dec close(target: ModelProperty, token: valueof string);
extern dec negate(target: ModelProperty, name: valueof string);
extern dec value(target: ModelProperty, mode: valueof string);
extern dec valueName(target: ModelProperty, name: valueof string);
extern dec implicit(target: ModelProperty, value: valueof string);
extern dec default(target: ModelProperty, value: valueof string);
extern dec expands(target: ModelProperty, text: valueof string);
extern dec count(target: ModelProperty, bound: valueof unknown, maximum?: valueof int32);
extern dec separator(target: ModelProperty, text: valueof string);
extern dec levels(target: ModelProperty, ...names: valueof string[]);
extern dec vars(target: ModelProperty, bindings: valueof Record<string[]>);
extern dec kind(target: ModelProperty, name: valueof string);
extern dec stdin(target: ModelProperty, text: valueof string);
extern dec conflicts(target: ModelProperty, ...others: ModelProperty[]);
extern dec overrides(target: ModelProperty, ...others: ModelProperty[]);
extern dec attach(target: ModelProperty, mode: valueof string);

extern dec aliases(target: EnumMember, ...names: valueof string[]);
extern dec implied(target: EnumMember);

extern dec listClose(target: UnionVariant, ...closers: valueof string[]);

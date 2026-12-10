/*
 * dc-lite.js - a small runtime for the interactive parts of the site.
 *
 * The design files (*.dc.html) describe interactive widgets as a template plus a
 * component class (renderVals / setState). This file runs those same templates in
 * a normal browser, without the design canvas:
 *
 *   {{ a.b }}               text, or part of an attribute value
 *   onClick="{{ fn }}"      event binding (onChange = "input" on inputs, "change" on selects)
 *   <sc-for list="{{ items }}" as="item"> ... </sc-for>
 *   <sc-if value="{{ flag }}"> ... </sc-if>
 *
 * Updates are patched into the existing DOM (not re-created), so focus, caret
 * position and button presses survive a re-render.
 */
(function () {
  'use strict';

  var EXPR = /\{\{\s*([^}]+?)\s*\}\}/g;
  var ONLY_EXPR = /^\s*\{\{\s*([^}]+?)\s*\}\}\s*$/;

  function lookup(expr, scope) {
    expr = expr.trim();
    if (expr === 'true') return true;
    if (expr === 'false') return false;
    if (expr === 'null') return null;
    if (/^-?\d+(\.\d+)?$/.test(expr)) return parseFloat(expr);
    return expr.split('.').reduce(function (o, k) { return o == null ? undefined : o[k]; }, scope);
  }

  function interpolate(str, scope) {
    return str.replace(EXPR, function (_, e) {
      var v = lookup(e, scope);
      return v == null ? '' : String(v);
    });
  }

  function eventName(attr, el) {
    var ev = attr.slice(2).toLowerCase();
    // React-style onChange fires on every keystroke for text inputs
    if (ev === 'change' && el.localName === 'input') return 'input';
    return ev;
  }

  // Render the children of `parent` (a fragment or element that is not in the document yet).
  function renderChildren(parent, scope) {
    Array.prototype.slice.call(parent.childNodes).forEach(function (node) {
      renderNode(node, scope);
    });
  }

  function renderNode(node, scope) {
    if (node.nodeType === 3) {
      if (node.nodeValue.indexOf('{{') !== -1) node.nodeValue = interpolate(node.nodeValue, scope);
      return;
    }
    if (node.nodeType !== 1) return;
    var tag = node.localName;

    if (tag === 'sc-for') {
      var m = ONLY_EXPR.exec(node.getAttribute('list') || '');
      var list = m ? lookup(m[1], scope) : [];
      var as = node.getAttribute('as') || 'item';
      var out = document.createDocumentFragment();
      (list || []).forEach(function (item) {
        var inner = {};
        for (var k in scope) inner[k] = scope[k];
        inner[as] = item;
        var chunk = document.createDocumentFragment();
        Array.prototype.forEach.call(node.childNodes, function (c) { chunk.appendChild(c.cloneNode(true)); });
        renderChildren(chunk, inner);
        out.appendChild(chunk);
      });
      node.replaceWith(out);
      return;
    }

    if (tag === 'sc-if') {
      var c = ONLY_EXPR.exec(node.getAttribute('value') || '');
      if (c && lookup(c[1], scope)) {
        renderChildren(node, scope);
        node.replaceWith.apply(node, Array.prototype.slice.call(node.childNodes));
      } else {
        node.remove();
      }
      return;
    }

    Array.prototype.slice.call(node.attributes).forEach(function (a) {
      if (a.value.indexOf('{{') === -1) return;
      var only = ONLY_EXPR.exec(a.value);
      if (/^on/i.test(a.name) && only) {
        var fn = lookup(only[1], scope);
        node.removeAttribute(a.name);
        if (typeof fn === 'function') {
          node.__dcHandlers = node.__dcHandlers || {};
          node.__dcHandlers[eventName(a.name, node)] = fn;
        }
        return;
      }
      node.setAttribute(a.name, interpolate(a.value, scope));
    });
    renderChildren(node, scope);
  }

  // ---- DOM patching ---------------------------------------------------------

  function listen(el, ev) {
    el.__dcBound = el.__dcBound || {};
    if (el.__dcBound[ev]) return;
    el.__dcBound[ev] = true;
    el.addEventListener(ev, function (e) {
      var h = el.__dcHandlers && el.__dcHandlers[ev];
      if (h) h(e);
    });
  }

  function syncFormValue(el) {
    if (el.localName !== 'input' && el.localName !== 'select' && el.localName !== 'textarea') return;
    if (!el.hasAttribute('value')) return;
    var v = el.getAttribute('value');
    if (el.value !== v) el.value = v;
  }

  // Bind events and set form values on a freshly rendered element tree.
  function activate(root) {
    var all = [root].concat(Array.prototype.slice.call(root.querySelectorAll ? root.querySelectorAll('*') : []));
    all.forEach(function (el) {
      if (el.nodeType !== 1) return;
      if (el.__dcHandlers) Object.keys(el.__dcHandlers).forEach(function (ev) { listen(el, ev); });
      syncFormValue(el);
    });
  }

  function sameNode(a, b) {
    return a.nodeType === b.nodeType && (a.nodeType !== 1 || a.localName === b.localName);
  }

  function patchChildren(cur, next) {
    var curKids = Array.prototype.slice.call(cur.childNodes);
    var nextKids = Array.prototype.slice.call(next.childNodes);
    nextKids.forEach(function (n, i) {
      var c = curKids[i];
      if (!c) {
        cur.appendChild(n);
        if (n.nodeType === 1) activate(n);
      } else if (!sameNode(c, n)) {
        cur.replaceChild(n, c);
        if (n.nodeType === 1) activate(n);
      } else {
        patchNode(c, n);
      }
    });
    for (var j = nextKids.length; j < curKids.length; j++) curKids[j].remove();
  }

  function patchNode(cur, next) {
    if (cur.nodeType === 3 || cur.nodeType === 8) {
      if (cur.nodeValue !== next.nodeValue) cur.nodeValue = next.nodeValue;
      return;
    }
    Array.prototype.slice.call(cur.attributes).forEach(function (a) {
      if (!next.hasAttribute(a.name)) cur.removeAttribute(a.name);
    });
    Array.prototype.forEach.call(next.attributes, function (a) {
      if (cur.getAttribute(a.name) !== a.value) cur.setAttribute(a.name, a.value);
    });
    cur.__dcHandlers = next.__dcHandlers;
    if (cur.__dcHandlers) Object.keys(cur.__dcHandlers).forEach(function (ev) { listen(cur, ev); });
    patchChildren(cur, next);
    syncFormValue(cur);
  }

  // ---- component base -------------------------------------------------------

  function DCLogic(props) {
    this.props = props || {};
    this.state = null;
    this._render = function () {};
  }
  DCLogic.prototype.setState = function (patch) {
    var s = {};
    var k;
    if (this.state) for (k in this.state) s[k] = this.state[k];
    for (k in patch) s[k] = patch[k];
    this.state = s;
    this._render();
  };
  DCLogic.prototype.renderVals = function () { return {}; };

  /*
   * mount(host, ComponentClass)
   * host: element containing a <template> with the widget markup.
   * Every data-* attribute on host is passed to the component as a prop.
   */
  function mount(host, ComponentClass) {
    var tpl = host.querySelector('template');
    if (!tpl) return null;
    var props = {};
    Object.keys(host.dataset).forEach(function (k) { props[k] = host.dataset[k]; });
    var comp = new ComponentClass(props);
    var view = document.createElement('div');
    view.style.display = 'contents';
    host.appendChild(view);
    var first = true;
    comp._render = function () {
      var frag = tpl.content.cloneNode(true);
      renderChildren(frag, comp.renderVals());
      var next = document.createElement('div');
      next.appendChild(frag);
      if (first) {
        while (next.firstChild) view.appendChild(next.firstChild);
        activate(view);
        first = false;
      } else {
        patchChildren(view, next);
      }
    };
    comp._render();
    return comp;
  }

  window.DCLogic = DCLogic;
  window.DCLite = {
    mount: mount,
    mountAll: function (selector, ComponentClass) {
      Array.prototype.forEach.call(document.querySelectorAll(selector), function (host) {
        mount(host, ComponentClass);
      });
    }
  };
})();
